"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import type { CreateOrganizationInput } from "@bachu/types";

import { apiClient } from "@/lib/api-client";

export function useOrganizations() {
  return useQuery({
    queryKey: ["organizations"],
    queryFn: apiClient.listOrganizations,
  });
}

export function useCreateOrganization() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (input: CreateOrganizationInput) => apiClient.createOrganization(input),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ["organizations"] });
    },
  });
}
