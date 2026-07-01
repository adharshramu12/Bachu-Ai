"use client";

import { useEffect, useRef, useState } from "react";

import {
  type AgentState,
  type DepartmentAnalysis,
  type FinalDecision,
  type MissionEvent,
  type MissionPlan,
  type ResearchSource,
  ROLE_ORDER,
  type Role,
} from "@bachu/types";

import { missionWsUrl } from "@/lib/api-client";

export interface RoleRuntime {
  state: AgentState;
  phase?: string;
  output?: DepartmentAnalysis;
}

export interface DebateTurn {
  round: number;
  speaker: string;
  label: string;
  respondingTo?: string | null;
  argument: string;
}

export interface RoleResearch {
  sources: ResearchSource[];
  count: number;
}

export interface MissionRunState {
  status: string | null;
  provider: string | null;
  research: { sources: ResearchSource[]; done: boolean } | null;
  roleResearch: Partial<Record<Role, RoleResearch>>;
  roles: Record<Role, RoleRuntime>;
  plan: MissionPlan | null;
  debate: {
    topic: string;
    participants: string[];
    labels: string[];
    turns: DebateTurn[];
    resolution: string | null;
  } | null;
  decision: FinalDecision | null;
  report: string;
  reportStreaming: boolean;
  checkpoint: { summary: string | null; decision: FinalDecision; round: number } | null;
  lastApprovalAction: string | null;
  memorySaved: boolean;
  completed: boolean;
  error: string | null;
}

function initialState(): MissionRunState {
  const roles = {} as Record<Role, RoleRuntime>;
  for (const role of ROLE_ORDER) roles[role] = { state: "waiting" };
  return {
    status: null,
    provider: null,
    research: null,
    roleResearch: {},
    roles,
    plan: null,
    debate: null,
    decision: null,
    report: "",
    reportStreaming: false,
    checkpoint: null,
    lastApprovalAction: null,
    memorySaved: false,
    completed: false,
    error: null,
  };
}

function apply(state: MissionRunState, event: MissionEvent): MissionRunState {
  const p = event.payload;
  const next: MissionRunState = { ...state, roles: { ...state.roles } };

  const setRole = (role: Role, patch: Partial<RoleRuntime>) => {
    next.roles[role] = { ...next.roles[role], ...patch };
  };

  switch (event.type) {
    case "mission.started": {
      // A new run is beginning — reset so a re-run ("Run again") never shows
      // stale cards, a leftover "completed" badge, or an old approval bar.
      const fresh = initialState();
      fresh.provider = (p.provider as string) ?? null;
      fresh.status = "queued";
      return fresh;
    }
    case "mission.status":
      next.status = (p.status as string) ?? next.status;
      break;
    case "research.started":
      next.research = { sources: [], done: false };
      break;
    case "research.completed":
      next.research = { sources: (p.sources as ResearchSource[]) ?? [], done: true };
      break;
    case "research.role.completed":
      next.roleResearch = {
        ...next.roleResearch,
        [p.role as Role]: {
          sources: (p.sources as ResearchSource[]) ?? [],
          count: (p.count as number) ?? 0,
        },
      };
      break;
    case "agent.waiting":
      setRole(p.role as Role, { state: "waiting" });
      break;
    case "agent.thinking":
      setRole(p.role as Role, { state: "thinking", phase: p.phase as string | undefined });
      break;
    case "agent.completed": {
      const role = p.role as Role;
      const phase = p.phase as string | undefined;
      setRole(role, { state: "completed", phase });
      if (role === "ceo" && phase === "planning") next.plan = p.output as MissionPlan;
      else if (role === "ceo" && phase === "deciding") next.decision = p.output as FinalDecision;
      else if (role !== "ceo") setRole(role, { output: p.output as DepartmentAnalysis });
      break;
    }
    case "debate.opened":
      next.debate = {
        topic: p.topic as string,
        participants: (p.participants as string[]) ?? [],
        labels: (p.labels as string[]) ?? [],
        turns: [],
        resolution: null,
      };
      break;
    case "debate.turn":
      if (next.debate) {
        next.debate = {
          ...next.debate,
          turns: [
            ...next.debate.turns,
            {
              round: (p.round as number) ?? 1,
              speaker: p.speaker as string,
              label: p.label as string,
              respondingTo: (p.respondingTo as string | null) ?? null,
              argument: p.argument as string,
            },
          ],
        };
      }
      break;
    case "debate.resolved":
      if (next.debate) next.debate = { ...next.debate, resolution: p.resolution as string };
      break;
    case "decision.made":
      next.decision = p.decision as FinalDecision;
      break;
    case "report.streaming":
      next.reportStreaming = true;
      next.report = "";
      break;
    case "report.delta":
      next.report = next.report + (p.text as string);
      break;
    case "report.ready":
      next.report = p.summary as string;
      next.reportStreaming = false;
      break;
    case "checkpoint.requested":
      next.checkpoint = {
        summary: (p.summary as string) ?? null,
        decision: p.decision as FinalDecision,
        round: (p.round as number) ?? 1,
      };
      break;
    case "checkpoint.resolved":
      next.checkpoint = null;
      next.lastApprovalAction = (p.action as string) ?? null;
      break;
    case "memory.saved":
      next.memorySaved = true;
      break;
    case "mission.completed":
      next.completed = true;
      if (p.status) next.status = p.status as string;
      if (p.summary) next.report = p.summary as string;
      if (p.decision) next.decision = p.decision as FinalDecision;
      break;
    case "mission.failed":
      next.error = (p.error as string) ?? "Mission failed";
      break;
  }
  return next;
}

/**
 * Subscribes to a mission's live event stream. The server replays the full
 * persisted timeline on connect, so we reset state on (re)open and rebuild.
 */
export function useMissionStream(missionId: string, enabled: boolean) {
  const [state, setState] = useState<MissionRunState>(initialState);
  const [connected, setConnected] = useState(false);
  const closedByUs = useRef(false);

  useEffect(() => {
    if (!enabled || !missionId) return;
    closedByUs.current = false;
    let ws: WebSocket | null = null;
    let retry: ReturnType<typeof setTimeout> | undefined;
    let attempts = 0;

    const connect = () => {
      ws = new WebSocket(missionWsUrl(missionId));
      ws.onopen = () => {
        attempts = 0;
        setConnected(true);
        setState(initialState()); // replay rebuilds from scratch
      };
      ws.onmessage = (e) => {
        try {
          const event = JSON.parse(e.data) as MissionEvent;
          setState((s) => apply(s, event));
        } catch {
          /* ignore malformed frame */
        }
      };
      ws.onclose = () => {
        setConnected(false);
        if (!closedByUs.current) {
          attempts += 1;
          // Exponential backoff (1.5s → max 10s) so a down backend isn't hammered.
          const delay = Math.min(1500 * 2 ** (attempts - 1), 10_000);
          retry = setTimeout(connect, delay);
        }
      };
      ws.onerror = () => ws?.close();
    };

    connect();
    return () => {
      closedByUs.current = true;
      if (retry) clearTimeout(retry);
      ws?.close();
    };
  }, [missionId, enabled]);

  return { state, connected };
}
