"use client";

import { FileText } from "lucide-react";

import type { FinalDecision } from "@bachu/types";

import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

export function ReportPanel({
  report,
  streaming,
  decision,
  memorySaved,
}: {
  report: string;
  streaming: boolean;
  decision: FinalDecision | null;
  memorySaved: boolean;
}) {
  return (
    <Card>
      <CardHeader className="flex-row items-center justify-between space-y-0">
        <CardTitle className="flex items-center gap-2 text-base">
          <FileText className="h-4 w-4 text-primary" />
          Executive report
        </CardTitle>
        {memorySaved ? <Badge variant="success">Saved to memory</Badge> : null}
      </CardHeader>
      <CardContent className="space-y-4">
        <p className="text-sm leading-relaxed">
          {report}
          {streaming ? <span className="ml-0.5 animate-pulse">▍</span> : null}
        </p>

        {decision ? (
          <div className="space-y-2 rounded-lg border border-border bg-card/50 p-4">
            <p className="text-sm font-semibold">{decision.decision}</p>
            <p className="text-xs text-muted-foreground">{decision.rationale}</p>
            {decision.approvedBudget ? (
              <p className="font-mono text-xs text-muted-foreground">
                Budget: {decision.approvedBudget}
              </p>
            ) : null}
            {decision.nextSteps.length > 0 ? (
              <div className="pt-1">
                <p className="mb-1 text-xs font-medium">Next steps</p>
                <ul className="list-disc space-y-0.5 pl-5 text-xs text-muted-foreground">
                  {decision.nextSteps.map((step, i) => (
                    <li key={i}>{step}</li>
                  ))}
                </ul>
              </div>
            ) : null}
          </div>
        ) : null}
      </CardContent>
    </Card>
  );
}
