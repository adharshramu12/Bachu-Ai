/**
 * API contract types — the envelopes and DTOs exchanged over HTTP.
 * Mirrors apps/api/app/schemas. Keep this file in lockstep with the backend.
 */

/** Standard success envelope. */
export interface ApiOk<T> {
  ok: true;
  data: T;
}

/** RFC-7807-ish problem detail used for all error responses. */
export interface ApiError {
  ok: false;
  error: {
    type: string;
    title: string;
    status: number;
    detail?: string;
    /** Field-level validation issues, when applicable. */
    issues?: Array<{ field: string; message: string }>;
  };
}

export type ApiResponse<T> = ApiOk<T> | ApiError;

/** Cursor-paginated list payload. */
export interface Paginated<T> {
  items: T[];
  nextCursor: string | null;
}

// ---- Health / readiness ----------------------------------------------------

export interface HealthStatus {
  status: "ok";
  service: string;
  version: string;
  environment: string;
  uptimeSeconds: number;
}

export interface ReadinessCheck {
  name: string;
  ok: boolean;
  detail?: string;
}

export interface ReadinessStatus {
  status: "ready" | "degraded";
  checks: ReadinessCheck[];
}

// ---- Create/Update DTOs (foundation slice) --------------------------------

export interface CreateOrganizationInput {
  name: string;
  slug?: string;
  description?: string | null;
}

export interface CreateMissionInput {
  title: string;
  goal?: string | null;
}

export interface ApprovalInput {
  action: "approve" | "reject" | "revise";
  note?: string | null;
}

// ---- AI provider settings --------------------------------------------------

export interface AIProviderInfo {
  id: string;
  label: string;
  requiresKey: boolean;
  defaultModel: string;
  notes: string;
  hasKey: boolean;
}

export interface AIConfig {
  /** The provider the user selected. */
  provider: string;
  /** The effective model for that selection. */
  model: string;
  /** The provider actually running (falls back to "mock" if unusable). */
  active: string;
  activeLabel: string;
  providers: AIProviderInfo[];
}

export interface AIConfigUpdate {
  provider: string;
  model?: string | null;
  apiKey?: string | null;
}

export interface AITestResult {
  ok: boolean;
  provider: string;
  detail: string;
}
