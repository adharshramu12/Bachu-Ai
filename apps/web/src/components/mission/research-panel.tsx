"use client";

import { Globe, Loader2 } from "lucide-react";

import type { ResearchSource } from "@bachu/types";

import { Card, CardContent } from "@/components/ui/card";
import { tierLabel } from "@/lib/knowledge";

/**
 * Shows the live web sources the org gathered before reasoning — the citations
 * that ground every seat's analysis in current, verifiable facts.
 */
export function ResearchPanel({
  research,
}: {
  research: { sources: ResearchSource[]; done: boolean };
}) {
  const { sources, done } = research;

  return (
    <Card className="bg-card/50">
      <CardContent className="p-4">
        <p className="mb-2 flex items-center gap-2 text-xs font-semibold uppercase tracking-wide text-muted-foreground">
          <Globe className="h-3.5 w-3.5" />
          Live web research
          {!done ? <Loader2 className="h-3 w-3 animate-spin" /> : null}
        </p>
        {!done ? (
          <p className="text-xs text-muted-foreground">Searching the web for current context…</p>
        ) : sources.length === 0 ? (
          // Never hide this silently — the org still reasoned, but ungrounded.
          // Make that visible instead of letting the panel vanish.
          <p className="text-xs text-amber-300/90">
            No live sources were found. Every seat reasoned without external web grounding for this
            mission.
          </p>
        ) : (
          <>
            <p className="mb-1.5 text-[11px] text-muted-foreground">
              {sources.length} source{sources.length === 1 ? "" : "s"} gathered and shared with every
              department before they reasoned.
            </p>
            <ul className="max-h-56 space-y-1 overflow-y-auto">
              {sources.map((s, i) => {
                const tier = tierLabel(s.tier);
                return (
                  <li key={i} className="truncate text-xs">
                    <span className="mr-1 text-muted-foreground">[{i + 1}]</span>
                    <a
                      href={s.url}
                      target="_blank"
                      rel="noreferrer"
                      className="text-primary hover:underline"
                    >
                      {s.title}
                    </a>
                    {tier ? (
                      <span className="ml-1.5 rounded border border-border px-1 text-[10px] uppercase text-muted-foreground">
                        {tier}
                      </span>
                    ) : null}
                  </li>
                );
              })}
            </ul>
          </>
        )}
      </CardContent>
    </Card>
  );
}
