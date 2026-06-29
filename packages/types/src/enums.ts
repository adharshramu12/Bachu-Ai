/**
 * Domain enumerations shared across BACHU.
 * These mirror the string enums stored in Postgres (kept as TEXT + CHECK for
 * forward-compatibility — see docs/DATABASE.md).
 */

export const MissionStatus = {
  Draft: "draft",
  Queued: "queued",
  Planning: "planning",
  Executing: "executing",
  Debating: "debating",
  Revising: "revising",
  AwaitingApproval: "awaiting_approval",
  Completed: "completed",
  Rejected: "rejected",
  Failed: "failed",
} as const;
export type MissionStatus = (typeof MissionStatus)[keyof typeof MissionStatus];

/** The roles that participate in a mission run (CEO + 5 departments). */
export const Role = {
  CEO: "ceo",
  CTO: "cto",
  Finance: "finance",
  Marketing: "marketing",
  Legal: "legal",
  Research: "research",
} as const;
export type Role = (typeof Role)[keyof typeof Role];

export const ROLE_ORDER: Role[] = ["ceo", "cto", "finance", "marketing", "legal", "research"];
export const ROLE_LABELS: Record<Role, string> = {
  ceo: "CEO",
  cto: "CTO",
  finance: "Finance",
  marketing: "Marketing",
  legal: "Legal",
  research: "Research",
};

/** Live agent state shown on each department card. */
export const AgentState = {
  Waiting: "waiting",
  Thinking: "thinking",
  Completed: "completed",
} as const;
export type AgentState = (typeof AgentState)[keyof typeof AgentState];

export const ApprovalAction = {
  Approve: "approve",
  Reject: "reject",
  Revise: "revise",
} as const;
export type ApprovalAction = (typeof ApprovalAction)[keyof typeof ApprovalAction];

export const OrganizationStatus = {
  Active: "active",
  Archived: "archived",
} as const;
export type OrganizationStatus = (typeof OrganizationStatus)[keyof typeof OrganizationStatus];

/**
 * Memory tiers. Only the storage shape exists in this phase; retrieval and
 * reasoning land in the AI orchestration phase (Prompt 3).
 */
export const MemoryTier = {
  Working: "working",
  Episodic: "episodic",
  Semantic: "semantic",
  Procedural: "procedural",
} as const;
export type MemoryTier = (typeof MemoryTier)[keyof typeof MemoryTier];

/** Generic event envelope kind. The event taxonomy expands in Prompt 3. */
export const EventType = {
  OrganizationCreated: "organization.created",
  MissionCreated: "mission.created",
  MissionStatusChanged: "mission.status_changed",
  System: "system",
} as const;
export type EventType = (typeof EventType)[keyof typeof EventType];
