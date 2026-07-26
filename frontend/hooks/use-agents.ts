"use client";

import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api/client";
import type { AgentType } from "@/lib/api/types";

export interface Agent {
  id: string;
  project_id: string;
  name: string;
  type: AgentType;
  created_at: string;
}

export function useAgents(projectId: string | undefined) {
  return useQuery({
    queryKey: ["agents", projectId],
    queryFn: () => api.get<Agent[]>(`/projects/${projectId}/agents`),
    enabled: Boolean(projectId),
  });
}
