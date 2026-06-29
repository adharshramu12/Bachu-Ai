import { NextResponse } from "next/server";

import { env } from "@/lib/env";

/**
 * Frontend health endpoint (for uptime checks / load balancers).
 * Reports the web app's own liveness and whether the upstream API is reachable.
 */
export const dynamic = "force-dynamic";

export async function GET() {
  let upstreamApi: "ok" | "unreachable" = "unreachable";
  try {
    const res = await fetch(`${env.NEXT_PUBLIC_API_BASE_URL}/api/v1/health`, {
      cache: "no-store",
      signal: AbortSignal.timeout(3000),
    });
    if (res.ok) upstreamApi = "ok";
  } catch {
    upstreamApi = "unreachable";
  }

  return NextResponse.json({
    status: "ok",
    service: "bachu-web",
    upstreamApi,
    timestamp: new Date().toISOString(),
  });
}
