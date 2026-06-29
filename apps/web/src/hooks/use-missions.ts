"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import type { ApprovalInput, CreateMissionInput } from "@bachu/types";

import { apiClient } from "@/lib/api-client";

export function useMissions(orgId: string) {
  return useQuery({
    queryKey: ["missions", orgId],
    queryFn: () => apiClient.listMissions(orgId),
    enabled: Boolean(orgId),
  });
}

export function useMission(missionId: string) {
  return useQuery({
    queryKey: ["mission", missionId],
    queryFn: () => apiClient.getMission(missionId),
    enabled: Boolean(missionId),
  });
}

export function useCreateMission(orgId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (input: CreateMissionInput) => apiClient.createMission(orgId, input),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ["missions", orgId] });
    },
  });
}

export function useStartMission(missionId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: () => apiClient.startMission(missionId),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ["mission", missionId] });
    },
  });
}

export function useApproval(missionId: string) {
  return useMutation({
    mutationFn: (input: ApprovalInput) => apiClient.submitApproval(missionId, input),
  });
}
