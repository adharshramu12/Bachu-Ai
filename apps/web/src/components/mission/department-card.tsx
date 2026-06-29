"use client";

import { Brain, CheckCircle2, Loader2 } from "lucide-react";

import { ROLE_LABELS, type Role } from "@bachu/types";

import type { RoleRuntime } from "@/hooks/use-mission-stream";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader } from "@/components/ui/card";
import { cn } from "@/lib/utils";

const STANCE_VARIANT: Record<string, "success" | "warning" | "destructive" | "muted"> = {
  supportive: "success",
  cautious: "warning",
  opposed: "destructive",
};

export function DepartmentCard({ role, runtime }: { role: Role; runtime: RoleRuntime }) {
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
        {state === "thinking" && <p className="text-xs text-primary/80">Thinking on Cerebras…</p>}
        {state === "completed" && output ? (
          <>
            <p className="text-sm font-medium leading-snug">{output.headline}</p>
            <p className="text-xs text-muted-foreground">{output.recommendation}</p>
            <div className="flex flex-wrap items-center gap-2 pt-1">
              <Badge variant={STANCE_VARIANT[output.stance] ?? "muted"}>{output.stance}</Badge>
              {output.budgetImpact ? (
                <span className="font-mono text-[11px] text-muted-foreground">
                  {output.budgetImpact}
                </span>
              ) : null}
            </div>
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
