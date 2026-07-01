"use client";

import { Brain, CheckCircle2, Loader2, Telescope } from "lucide-react";

import { ROLE_LABELS, type Role } from "@bachu/types";

import type { RoleResearch, RoleRuntime } from "@/hooks/use-mission-stream";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader } from "@/components/ui/card";
import { kindLabel } from "@/lib/knowledge";
import { cn } from "@/lib/utils";

const STANCE_VARIANT: Record<string, "success" | "warning" | "destructive" | "muted"> = {
  supportive: "success",
  cautious: "warning",
  opposed: "destructive",
};

export function DepartmentCard({
  role,
  runtime,
  research,
}: {
  role: Role;
  runtime: RoleRuntime;
  research?: RoleResearch;
}) {
  const { state, output, phase } = runtime;
  return (
    <Card
      className={cn(
        "transition-colors",
        state === "thinking" && "border-primary/50",
        state === "completed" && "border-emerald-500/30",
      )}
    >
      <CardHeader className="flex-row items-center justify-between space-y-0 p-4">
        <div className="flex items-center gap-2">
          <span className="text-sm font-semibold">{ROLE_LABELS[role]}</span>
          {phase ? (
            <span className="text-[10px] uppercase text-muted-foreground">{phase}</span>
          ) : null}
        </div>
        <StateBadge state={state} />
      </CardHeader>
      <CardContent className="space-y-2 p-4 pt-0">
        {state === "waiting" && <p className="text-xs text-muted-foreground">Waiting…</p>}
        {state === "thinking" && <p className="text-xs text-primary/80">Thinking…</p>}
        {state === "completed" && output ? (
          <>
            <p className="text-sm font-medium leading-snug">{output.headline}</p>
            <p className="text-xs text-muted-foreground">{output.recommendation}</p>
            {output.failureMode ? (
              <p className="text-[11px] leading-snug text-amber-300/90">
                <span className="font-semibold">Pre-mortem:</span> {output.failureMode}
              </p>
            ) : null}
            {output.conditions && output.conditions.length > 0 ? (
              <div className="text-[11px] text-muted-foreground">
                <span className="font-semibold text-foreground/70">Would say yes if:</span>
                <ul className="ml-3 list-disc">
                  {output.conditions.map((c, i) => (
                    <li key={i}>{c}</li>
                  ))}
                </ul>
              </div>
            ) : null}
            <div className="flex flex-wrap items-center gap-2 pt-1">
              <Badge variant={STANCE_VARIANT[output.stance] ?? "muted"}>{output.stance}</Badge>
              {output.budgetImpact ? (
                <span className="font-mono text-[11px] text-muted-foreground">
                  {output.budgetImpact}
                </span>
              ) : null}
            </div>
            {research && research.count > 0 ? (
              <p className="flex items-center gap-1 pt-0.5 text-[11px] text-muted-foreground">
                <Telescope className="h-3 w-3" />
                Researched via{" "}
                {[...new Set(research.sources.map((s) => kindLabel(s.kind)))].join(", ")} ·{" "}
                {research.count} source{research.count === 1 ? "" : "s"}
              </p>
            ) : null}
          </>
        ) : null}
        {state === "completed" && !output ? (
          <p className="text-xs text-muted-foreground">Done.</p>
        ) : null}
      </CardContent>
    </Card>
  );
}

function StateBadge({ state }: { state: RoleRuntime["state"] }) {
  if (state === "completed")
    return (
      <span className="inline-flex items-center gap-1 text-xs text-emerald-400">
        <CheckCircle2 className="h-3.5 w-3.5" /> Completed
      </span>
    );
  if (state === "thinking")
    return (
      <span className="inline-flex items-center gap-1 text-xs text-primary">
        <Loader2 className="h-3.5 w-3.5 animate-spin" /> Thinking
      </span>
    );
  return (
    <span className="inline-flex items-center gap-1 text-xs text-muted-foreground">
      <Brain className="h-3.5 w-3.5" /> Waiting
    </span>
  );
}
