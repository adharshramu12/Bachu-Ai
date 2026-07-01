"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import type { AIConfigUpdate } from "@bachu/types";

import { apiClient } from "@/lib/api-client";

/** The active AI provider/model — drives the Settings screen and the header chip. */
export function useAiConfig() {
  return useQuery({
    queryKey: ["ai-config"],
    queryFn: apiClient.getAiConfig,
    staleTime: 30_000,
  });
}

export function useUpdateAiConfig() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (input: AIConfigUpdate) => apiClient.updateAiConfig(input),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ["ai-config"] });
    },
  });
}

export function useTestAiConfig() {
  return useMutation({ mutationFn: (input?: AIConfigUpdate) => apiClient.testAiConfig(input) });
}
