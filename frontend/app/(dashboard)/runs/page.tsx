"use client";

import { Topbar } from "@/components/layout/topbar";
import { RunsList } from "@/components/dashboard/runs-list";
import { useProjects } from "@/hooks/use-projects";
import { useWorkflows } from "@/hooks/use-workflows";

export default function RunsPage() {
  const { data: projects } = useProjects();
  const project = projects?.[0];
  const { data: runs } = useWorkflows(project?.id);

  return (
    <>
      <Topbar title="Runs" />
      <div className="mx-auto max-w-4xl px-6 py-8">
        <RunsList runs={runs ?? []} />
      </div>
    </>
  );
}
