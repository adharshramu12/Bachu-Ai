"use client";

import { Gavel, MessagesSquare } from "lucide-react";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { MissionRunState } from "@/hooks/use-mission-stream";

export function DebatePanel({ debate }: { debate: NonNullable<MissionRunState["debate"]> }) {
  return (
    <Card className="border-amber-500/30">
      <CardHeader>
        <CardTitle className="flex items-center gap-2 text-base">
          <MessagesSquare className="h-4 w-4 text-amber-400" />
          Boardroom debate
        </CardTitle>
        <p className="text-sm text-muted-foreground">{debate.topic}</p>
      </CardHeader>
      <CardContent className="space-y-3">
        {debate.turns.map((turn, i) => (
          <div key={i} className="rounded-lg border border-border bg-card/50 p-3">
            <p className="mb-1 text-xs font-semibold text-foreground">{turn.label}</p>
            <p className="text-sm text-muted-foreground">{turn.argument}</p>
          </div>
        ))}
        {debate.resolution ? (
          <div className="rounded-lg border border-emerald-500/30 bg-emerald-500/5 p-3">
            <p className="mb-1 flex items-center gap-1.5 text-xs font-semibold text-emerald-400">
              <Gavel className="h-3.5 w-3.5" /> CEO resolution
            </p>
            <p className="text-sm">{debate.resolution}</p>
          </div>
        ) : (
          <p className="text-xs text-muted-foreground">CEO is mediating…</p>
        )}
      </CardContent>
    </Card>
  );
}
