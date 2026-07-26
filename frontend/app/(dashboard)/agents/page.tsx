"use client";

import { Topbar } from "@/components/layout/topbar";
import { AgentRoster } from "@/components/dashboard/agent-roster";
import { useProjects } from "@/hooks/use-projects";
import { useAgents } from "@/hooks/use-agents";

export default function AgentsPage() {
  const { data: projects } = useProjects();
  const project = projects?.[0];
  const { data: agents } = useAgents(project?.id);

  return (
    <>
      <Topbar title="Agents" />
      <div className="mx-auto max-w-4xl px-6 py-8">
        <AgentRoster agents={agents ?? []} />
      </div>
    </>
  );
}
