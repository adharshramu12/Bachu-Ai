"use client";

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Separator } from "@/components/ui/separator";
import { useHealth, useReadiness } from "@/hooks/use-health";
import { StatusDot } from "./status-dot";

/**
 * Live system status — the visible end of the foundation's vertical slice
 * (web → API → Postgres). Gracefully reflects API-down and DB-down states.
 */
export function SystemStatus() {
  const health = useHealth();
  const readiness = useReadiness();

  const apiStatus = health.isLoading ? "loading" : health.isError ? "error" : "ok";

  const dbCheck = readiness.data?.checks.find((c) => c.name === "database");
  const dbStatus = readiness.isLoading
    ? "loading"
    : readiness.isError
      ? "error"
      : dbCheck?.ok
        ? "ok"
        : "warn";

  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-base">System status</CardTitle>
        <CardDescription>Live connectivity across the stack.</CardDescription>
      </CardHeader>
      <CardContent className="space-y-3 text-sm">
        <Row label="Web app" status="ok" detail="running" />
        <Separator />
        <Row
          label="API service"
          status={apiStatus}
          detail={
            health.data
              ? `v${health.data.version} · ${health.data.environment}`
              : health.isError
                ? "unreachable"
                : "checking…"
          }
        />
        <Separator />
        <Row
          label="Database (Supabase)"
          status={dbStatus}
          detail={
            readiness.isError
              ? "unknown"
              : dbCheck
                ? dbCheck.ok
                  ? "connected"
                  : "not ready"
                : "checking…"
          }
        />
      </CardContent>
    </Card>
  );
}

function Row({
  label,
  status,
  detail,
}: {
  label: string;
  status: "ok" | "warn" | "error" | "loading";
  detail: string;
}) {
  return (
    <div className="flex items-center justify-between">
      <div className="flex items-center gap-2">
        <StatusDot status={status} />
        <span>{label}</span>
      </div>
      <span className="font-mono text-xs text-muted-foreground">{detail}</span>
    </div>
  );
}
