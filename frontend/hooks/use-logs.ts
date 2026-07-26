"use client";

import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api/client";

export interface LogEntry {
  id: string;
  level: "debug" | "info" | "warning" | "error";
  message: string;
  metadata: Record<string, unknown>;
  created_at: string;
}

export function useWorkflowLogs(runId: string | undefined, opts: { isActive?: boolean } = {}) {
  return useQuery({
    queryKey: ["workflow-logs", runId],
    queryFn: () => api.get<LogEntry[]>(`/workflows/${runId}/logs`),
    enabled: Boolean(runId),
    refetchInterval: opts.isActive ? 2000 : false,
  });
}
