"use client";

import { AnimatePresence, motion } from "framer-motion";
import { CornerDownRight, Gavel, MessagesSquare } from "lucide-react";

import { ROLE_LABELS, type Role } from "@bachu/types";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { roleColor } from "@/lib/role-colors";
import { cn } from "@/lib/utils";
import type { MissionRunState, RoleRuntime } from "@/hooks/use-mission-stream";

const ROUND_LABELS: Record<number, string> = {
  1: "Round 1 · Opening positions",
  2: "Round 2 · Rebuttals",
  3: "Round 3 · Closing arguments",
};

export function BoardroomPanel({
  debate,
  roles,
}: {
  debate: NonNullable<MissionRunState["debate"]>;
  roles: Record<Role, RoleRuntime>;
}) {
  const rounds = [...new Set(debate.turns.map((t) => t.round))].sort((a, b) => a - b);

  return (
    <Card className="border-amber-500/30">
      <CardHeader>
        <CardTitle className="flex items-center gap-2 text-base">
          <MessagesSquare className="h-4 w-4 text-amber-400" />
          Boardroom debate
        </CardTitle>
        <p className="text-sm text-muted-foreground">{debate.topic}</p>

        {/* Seating strip — one chip per participant, pulsing while they speak. */}
        <div className="flex flex-wrap gap-2 pt-2">
          {debate.participants.map((role) => {
            const color = roleColor(role);
            const speaking =
              roles[role as Role]?.state === "thinking" && roles[role as Role]?.phase === "debate";
            return (
              <span
                key={role}
                className={cn(
                  "inline-flex items-center gap-1.5 rounded-full border px-2.5 py-1 text-xs font-medium transition-shadow",
                  color.border,
                  color.text,
                  color.bg,
                  speaking && "shadow-[0_0_0_3px_rgba(255,255,255,0.06)]",
                )}
              >
                <span
                  className={cn("h-1.5 w-1.5 rounded-full", color.dot, speaking && "animate-pulse")}
                />
                {ROLE_LABELS[role as Role] ?? role}
                {speaking ? (
                  <span className="text-[10px] text-muted-foreground">speaking…</span>
                ) : null}
              </span>
            );
          })}
        </div>
      </CardHeader>
      <CardContent className="space-y-4">
        {rounds.map((round) => (
          <div key={round} className="space-y-2">
            <p className="text-[11px] font-semibold uppercase tracking-wide text-muted-foreground">
              {ROUND_LABELS[round] ?? `Round ${round}`}
            </p>
            <AnimatePresence initial={false}>
              {debate.turns
                .filter((t) => t.round === round)
                .map((turn, i) => {
                  const color = roleColor(turn.speaker);
                  return (
                    <motion.div
                      key={`${round}-${turn.speaker}-${i}`}
                      initial={{ opacity: 0, y: 8 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ duration: 0.25 }}
                      className={cn("rounded-lg border-l-4 bg-card/50 p-3", color.border)}
                    >
                      <div className="mb-1 flex items-center gap-2">
                        <span className={cn("text-xs font-semibold", color.text)}>
                          {ROLE_LABELS[turn.speaker as Role] ?? turn.label}
                        </span>
                        {turn.respondingTo ? (
                          <span className="inline-flex items-center gap-1 text-[11px] text-muted-foreground">
                            <CornerDownRight className="h-3 w-3" />
                            replying to{" "}
                            {ROLE_LABELS[turn.respondingTo as Role] ?? turn.respondingTo}
                          </span>
                        ) : null}
                      </div>
                      <p className="text-sm text-muted-foreground">{turn.argument}</p>
                    </motion.div>
                  );
                })}
            </AnimatePresence>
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
