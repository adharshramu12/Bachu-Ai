"use client";

import { useQuery } from "@tanstack/react-query";

import { apiClient } from "@/lib/api-client";

/** Liveness of the API process. */
export function useHealth() {
  return useQuery({
    queryKey: ["health"],
    queryFn: apiClient.getHealth,
    refetchInterval: 30_000,
  });
}

/** Readiness incl. database connectivity — drives the system status panel. */
export function useReadiness() {
  return useQuery({
    queryKey: ["readiness"],
    queryFn: apiClient.getReadiness,
    refetchInterval: 15_000,
  });
}
