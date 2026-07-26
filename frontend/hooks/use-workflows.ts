"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "@/lib/api/client";
import type { Task, WorkflowRun } from "@/lib/api/types";

export function useWorkflows(projectId: string | undefined) {
  return useQuery({
    queryKey: ["workflows", projectId],
    queryFn: () => api.get<WorkflowRun[]>(`/workflows?project_id=${projectId}`),
    enabled: Boolean(projectId),
    refetchInterval: (query) => {
      const hasActiveRun = query.state.data?.some(
        (run) => run.status === "running" || run.status === "pending"
      );
      return hasActiveRun ? 3000 : false;
    },
  });
}

export function useWorkflow(runId: string | undefined) {
  return useQuery({
    queryKey: ["workflow", runId],
    queryFn: () => api.get<WorkflowRun>(`/workflows/${runId}`),
    enabled: Boolean(runId),
    refetchInterval: (query) => {
      const status = query.state.data?.status;
      return status === "running" || status === "pending" ? 2000 : false;
    },
  });
}

export function useWorkflowTasks(runId: string | undefined, opts: { isActive?: boolean } = {}) {
  return useQuery({
    queryKey: ["workflow-tasks", runId],
    queryFn: () => api.get<Task[]>(`/workflows/${runId}/tasks`),
    enabled: Boolean(runId),
    refetchInterval: opts.isActive ? 2000 : false,
  });
}

export function useWorkflowReport(runId: string | undefined) {
  return useQuery({
    queryKey: ["workflow-report", runId],
    queryFn: () => api.get<{ report: string | null }>(`/workflows/${runId}/report`),
    enabled: Boolean(runId),
  });
}

export function useStartWorkflow(projectId: string | undefined) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (goal: string) =>
      api.post<WorkflowRun>("/workflows", { project_id: projectId, goal }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["workflows", projectId] });
    },
  });
}
