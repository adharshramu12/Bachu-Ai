"use client";

import { Play, Rocket, Sparkles } from "lucide-react";

import { ROLE_ORDER } from "@bachu/types";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { StatusDot } from "@/components/shell/status-dot";
import { useMission, useApproval, useStartMission } from "@/hooks/use-missions";
import { useMissionStream } from "@/hooks/use-mission-stream";
import { DepartmentCard } from "./department-card";
import { BoardroomPanel } from "./boardroom-panel";
import { ApprovalBar } from "./approval-bar";
import { ReportPanel } from "./report-panel";
import { ResearchPanel } from "./research-panel";

const RUNNING = new Set([
  "queued",
  "planning",
  "executing",
  "debating",
  "revising",
  "awaiting_approval",
]);

const STATUS_VARIANT: Record<string, "success" | "warning" | "destructive" | "muted" | "default"> =
  {
    completed: "success",
    awaiting_approval: "warning",
    failed: "destructive",
    rejected: "destructive",
  };

export function MissionRunner({ missionId }: { missionId: string }) {
  const mission = useMission(missionId);
  const { state, connected } = useMissionStream(missionId, true);
  const start = useStartMission(missionId);
  const approval = useApproval(missionId);

  const status = state.status ?? mission.data?.status ?? "draft";
  const isRunning = RUNNING.has(status);
  // Render the run view if it's live OR if a previous run already produced state.
  const started =
    state.status !== null || isRunning || (mission.data ? mission.data.status !== "draft" : false);
  const startLabel = ["completed", "failed", "rejected"].includes(status)
    ? "Run again"
    : "Start mission";

  const providerLabels: Record<string, string> = {
    ollama: "Ollama (local)",
    nvidia: "NVIDIA NIM",
    openrouter: "OpenRouter",
    openai: "OpenAI",
    anthropic: "Claude",
    cerebras: "Cerebras",
    mock: "Demo mode (no AI key)",
  };
  const providerLabel = state.provider
    ? (providerLabels[state.provider] ?? state.provider)
    : null;

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div className="space-y-1">
          <div className="flex items-center gap-2">
            <h2 className="text-lg font-semibold">{mission.data?.title ?? "Mission"}</h2>
            <Badge variant={STATUS_VARIANT[status] ?? "default"}>{status.replace("_", " ")}</Badge>
          </div>
          {mission.data?.goal ? (
            <p className="max-w-2xl text-sm text-muted-foreground">{mission.data.goal}</p>
          ) : null}
          <div className="flex items-center gap-3 pt-1">
            <StatusDot
              status={connected ? "ok" : "loading"}
              label={connected ? "live" : "connecting"}
            />
            {providerLabel ? (
              <span className="inline-flex items-center gap-1 text-xs text-muted-foreground">
                <Sparkles className="h-3 w-3" /> {providerLabel}
              </span>
            ) : null}
          </div>
        </div>
        <Button onClick={() => start.mutate()} disabled={isRunning || start.isPending}>
          {isRunning ? <Rocket className="animate-pulse" /> : <Play />}
          {isRunning ? "Running…" : startLabel}
        </Button>
      </div>

      {state.error ? (
        <Card className="border-destructive/40">
          <CardContent className="p-4 text-sm text-destructive-foreground">
            Mission failed: {state.error}
          </CardContent>
        </Card>
      ) : null}

      {!started ? (
        <Card className="border-dashed">
          <CardContent className="flex flex-col items-center gap-2 py-12 text-center">
            <Rocket className="h-6 w-6 text-primary" />
            <p className="text-sm font-medium">Ready to run</p>
            <p className="max-w-md text-xs text-muted-foreground">
              Start the mission and watch the CEO plan, five departments analyze in parallel, a
              debate play out, and a final decision form — streamed live.
            </p>
          </CardContent>
        </Card>
      ) : null}

      {state.research ? <ResearchPanel research={state.research} /> : null}

      {state.plan?.summary ? (
        <Card className="bg-card/50">
          <CardContent className="p-4">
            <p className="mb-1 text-xs font-semibold uppercase tracking-wide text-muted-foreground">
              CEO plan
            </p>
            <p className="text-sm">{state.plan.summary}</p>
          </CardContent>
        </Card>
      ) : null}

      {/* Department grid */}
      {started ? (
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
          {ROLE_ORDER.map((role) => (
            <DepartmentCard
              key={role}
              role={role}
              runtime={state.roles[role]}
              research={state.roleResearch[role]}
            />
          ))}
        </div>
      ) : null}

      {state.debate ? <BoardroomPanel debate={state.debate} roles={state.roles} /> : null}

      {state.checkpoint ? (
        <ApprovalBar
          decision={state.checkpoint.decision}
          pending={approval.isPending}
          onAction={(action, note) => approval.mutate({ action, note })}
        />
      ) : null}

      {state.report || state.reportStreaming || state.completed ? (
        <ReportPanel
          report={state.report}
          streaming={state.reportStreaming}
          decision={state.decision}
          memorySaved={state.memorySaved}
        />
      ) : null}
    </div>
  );
}
