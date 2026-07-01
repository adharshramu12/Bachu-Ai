/**
 * Single source of truth for API route paths.
 * The web API client builds URLs from here; the backend mounts the same paths
 * (kept in sync manually — see apps/api/app/api/router.py). This avoids
 * magic strings drifting between client and server.
 */
import { API_VERSION } from "./constants";

const base = `/api/${API_VERSION}`;

export const apiRoutes = {
  health: `${base}/health`,
  readiness: `${base}/health/ready`,
  dbCheck: `${base}/health/db`,
  organizations: `${base}/organizations`,
  organization: (id: string) => `${base}/organizations/${id}`,
  // Missions
  missions: (orgId: string) => `${base}/organizations/${orgId}/missions`,
  mission: (missionId: string) => `${base}/missions/${missionId}`,
  missionStart: (missionId: string) => `${base}/missions/${missionId}/start`,
  missionApproval: (missionId: string) => `${base}/missions/${missionId}/approval`,
  missionTimeline: (missionId: string) => `${base}/missions/${missionId}/timeline`,
  // AI provider settings
  aiConfig: `${base}/ai/config`,
  aiConfigTest: `${base}/ai/config/test`,
} as const;

export type ApiRoutes = typeof apiRoutes;

/** WebSocket path for a mission's live event stream (relative to the API host). */
export function missionWsPath(missionId: string): string {
  return `/ws/missions/${missionId}`;
}
