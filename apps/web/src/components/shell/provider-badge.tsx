"use client";

import Link from "next/link";
import { Cpu } from "lucide-react";

import { Badge } from "@/components/ui/badge";
import { useAiConfig } from "@/hooks/use-ai-config";

/**
 * Header chip showing the AI provider that's actually running. Click to open
 * Settings and switch providers. Replaces the old hardcoded "Cerebras" label.
 */
export function ProviderBadge() {
  const { data } = useAiConfig();
  const label = data?.activeLabel ?? "AI provider";
  const isDemo = data?.active === "mock";

  return (
    <Link href="/settings" title="AI provider settings" className="shrink-0">
      <Badge
        variant={isDemo ? "warning" : "muted"}
        className="cursor-pointer gap-1.5 hover:opacity-80"
      >
        <Cpu className="h-3 w-3" />
        {label}
      </Badge>
    </Link>
  );
}
