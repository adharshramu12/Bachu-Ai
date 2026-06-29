"use client";

import { AlertTriangle } from "lucide-react";

import { isApiConfigured } from "@/lib/env";
import { useHealth } from "@/hooks/use-health";

/**
 * Shows a clear banner when the backend API is unreachable, so the app never
 * silently appears broken (the #1 cause of "nothing works" in a split deploy).
 */
export function ApiBanner() {
  const health = useHealth();

  // Healthy or still doing the first check → no banner.
  if (!health.isError) return null;

  return (
    <div className="border-b border-amber-500/30 bg-amber-500/10 px-5 py-2 text-xs text-amber-300">
      <span className="inline-flex items-center gap-2">
        <AlertTriangle className="h-3.5 w-3.5 shrink-0" />
        Backend not connected
        {isApiConfigured ? "." : " — set NEXT_PUBLIC_API_BASE_URL to your deployed API URL."} Live
        features stay unavailable until the API is reachable.
      </span>
    </div>
  );
}
