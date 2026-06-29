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
