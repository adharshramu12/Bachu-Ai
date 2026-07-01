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
  AIConfig,
  AIConfigUpdate,
  AITestResult,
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

  let res: Response;
  try {
    res = await fetch(`${env.NEXT_PUBLIC_API_BASE_URL}${path}`, {
      ...init,
      headers: { "content-type": "application/json", ...(init?.headers ?? {}) },
      signal: controller.signal,
      cache: "no-store",
    });
  } catch (err) {
    // Network failure / CORS / DNS / aborted — surface a clear message.
    const reason =
      err instanceof DOMException && err.name === "AbortError" ? "timed out" : "unreachable";
    throw new ApiClientError(
      0,
      "network",
      `Could not reach the API (${reason}). Is the backend running?`,
    );
  } finally {
    clearTimeout(timeout);
  }

  let body: ApiResponse<T> | null = null;
  try {
    body = (await res.json()) as ApiResponse<T>;
  } catch {
    // Non-JSON response (proxy error page, 502, wrong URL, etc.).
    throw new ApiClientError(
      res.status,
      "non-json",
      `Unexpected response from the API (HTTP ${res.status}).`,
    );
  }

  if (!body || body.ok !== true) {
    const e = body && "error" in body ? body.error : undefined;
    throw new ApiClientError(
      e?.status ?? res.status,
      e?.type ?? "error",
      e ? `${e.title}${e.detail ? `: ${e.detail}` : ""}` : `Request failed (HTTP ${res.status}).`,
      e?.issues,
    );
  }
  return body.data;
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

  // AI provider settings
  getAiConfig: () => request<AIConfig>(apiRoutes.aiConfig),
  updateAiConfig: (input: AIConfigUpdate) =>
    request<AIConfig>(apiRoutes.aiConfig, { method: "PUT", body: JSON.stringify(input) }),
  testAiConfig: (input?: AIConfigUpdate) =>
    request<AITestResult>(apiRoutes.aiConfigTest, {
      method: "POST",
      body: JSON.stringify(input ?? {}),
    }),
};

/** Build the absolute WebSocket URL for a mission stream from the API base URL. */
export function missionWsUrl(missionId: string): string {
  const base = env.NEXT_PUBLIC_API_BASE_URL.replace(/^http/, "ws");
  return `${base}${missionWsPath(missionId)}`;
}
