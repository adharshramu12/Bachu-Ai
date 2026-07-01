/**
 * Domain entity types — the canonical shapes returned by the API read models.
 * Field names are camelCase on the wire; the API serializes snake_case DB
 * columns to camelCase (see apps/api/app/schemas).
 */
import type { MemoryTier, MissionStatus, OrganizationStatus } from "./enums";

/** Common audit fields present on every persisted entity. */
export interface Timestamps {
  createdAt: string; // ISO-8601
  updatedAt: string; // ISO-8601
  deletedAt: string | null; // soft-delete marker
}

export interface User extends Timestamps {
  id: string;
  email: string;
  displayName: string | null;
}

export interface Organization extends Timestamps {
  id: string;
  ownerId: string | null;
  name: string;
  slug: string;
  description: string | null;
  status: OrganizationStatus;
}

export interface OrganizationSettings extends Timestamps {
  id: string;
  organizationId: string;
  /** Free-form JSON settings bag; typed per-key as features land. */
  settings: Record<string, unknown>;
}

export interface Department extends Timestamps {
  id: string;
  organizationId: string;
  name: string;
  charter: string | null;
}

// ---- AI structured outputs (camelCase on the wire) ------------------------

export interface MissionPlan {
  summary: string;
  objectives: string[];
  briefs: Record<string, string>;
}

export type Stance = "supportive" | "cautious" | "opposed";

export interface DepartmentAnalysis {
  headline: string;
  recommendation: string;
  keyPoints: string[];
  risks: string[];
  /** Pre-mortem: the single most likely cause of failure. */
  failureMode: string | null;
  /** Conditions that would flip a cautious/opposed seat to yes. */
  conditions: string[];
  budgetImpact: string | null;
  stance: Stance;
  confidence: number;
}

/** A cited web source gathered during live research. */
export interface ResearchSource {
  title: string;
  url: string;
  /** Source-quality tier: 1 = official/academic/source, 2 = default, 3 = community. */
  tier: number;
  /** Which adapter produced this result: "web" | "wikipedia" | "arxiv" | "github" | "hackernews". */
  kind: string;
}

export interface FinalDecision {
  decision: string;
  rationale: string;
  approvedBudget: string | null;
  nextSteps: string[];
}

export interface Mission extends Timestamps {
  id: string;
  organizationId: string;
  title: string;
  goal: string | null;
  status: MissionStatus;
  plan: MissionPlan | null;
  finalDecision: FinalDecision | null;
  executiveSummary: string | null;
  approvalStatus: string | null;
  approvalNote: string | null;
  error: string | null;
}

/** A realtime mission event as streamed over the WebSocket / replayed via REST. */
export interface MissionEvent {
  type: string;
  missionId: string;
  seq: number;
  ts: string;
  payload: Record<string, unknown>;
}

export interface OrgEvent extends Timestamps {
  id: string;
  organizationId: string;
  missionId: string | null;
  type: string;
  payload: Record<string, unknown>;
}

export interface Memory extends Timestamps {
  id: string;
  organizationId: string;
  missionId: string | null;
  tier: MemoryTier;
  content: string;
  /** Reserved for pgvector in a later phase; null in the foundation. */
  embedding: number[] | null;
}
