/**
 * Typed API client (web → API).
 *
 * - URLs come from @bachu/shared (shared with the backend route definitions).
 * - Request/response types come from @bachu/types (shared contract).
 * - The `{ ok, data | error }` envelope is unwrapped here so callers work with
 *   plain data and a typed `ApiClientError`.
 */
import { apiRoutes, DEFAULT_REQUEST_TIMEOUT_MS, missionWsPath } from "@bachu/shared";
import type {
  ApiResponse,
  ApprovalInput,
  CreateMissionInput,
  CreateOrganizationInput,
  HealthStatus,
  Mission,
  MissionEvent,
  Organization,
  ReadinessStatus,
} from "@bachu/types";

import { env } from "./env";

export class ApiClientError extends Error {
  constructor(
    public readonly status: number,
    public readonly type: string,
    message: string,
    public readonly issues?: Array<{ field: string; message: string }>,
  ) {
    super(message);
    this.name = "ApiClientError";
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), DEFAULT_REQUEST_TIMEOUT_MS);

  try {
    const res = await fetch(`${env.NEXT_PUBLIC_API_BASE_URL}${path}`, {
      ...init,
      headers: { "content-type": "application/json", ...(init?.headers ?? {}) },
      signal: controller.signal,
      cache: "no-store",
    });

    const body = (await res.json()) as ApiResponse<T>;
    if (!body.ok) {
      const detail = body.error.detail ? `: ${body.error.detail}` : "";
      throw new ApiClientError(
        body.error.status,
        body.error.type,
        `${body.error.title}${detail}`,
        body.error.issues,
      );
    }
    return body.data;
  } finally {
    clearTimeout(timeout);
  }
}

export const apiClient = {
  getHealth: () => request<HealthStatus>(apiRoutes.health),
  getReadiness: () => request<ReadinessStatus>(apiRoutes.readiness),
  listOrganizations: () => request<Organization[]>(apiRoutes.organizations),
  getOrganization: (id: string) => request<Organization>(apiRoutes.organization(id)),
  createOrganization: (input: CreateOrganizationInput) =>
    request<Organization>(apiRoutes.organizations, {
      method: "POST",
      body: JSON.stringify(input),
    }),

  // Missions
  listMissions: (orgId: string) => request<Mission[]>(apiRoutes.missions(orgId)),
  getMission: (missionId: string) => request<Mission>(apiRoutes.mission(missionId)),
  createMission: (orgId: string, input: CreateMissionInput) =>
    request<Mission>(apiRoutes.missions(orgId), {
      method: "POST",
      body: JSON.stringify(input),
    }),
  startMission: (missionId: string) =>
    request<Mission>(apiRoutes.missionStart(missionId), { method: "POST" }),
  submitApproval: (missionId: string, input: ApprovalInput) =>
    request<{ accepted: boolean }>(apiRoutes.missionApproval(missionId), {
      method: "POST",
      body: JSON.stringify(input),
    }),
  getTimeline: (missionId: string) => request<MissionEvent[]>(apiRoutes.missionTimeline(missionId)),
};

/** Build the absolute WebSocket URL for a mission stream from the API base URL. */
export function missionWsUrl(missionId: string): string {
  const base = env.NEXT_PUBLIC_API_BASE_URL.replace(/^http/, "ws");
  return `${base}${missionWsPath(missionId)}`;
}
