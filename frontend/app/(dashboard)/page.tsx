"use client";

import { useState } from "react";
import { Topbar } from "@/components/layout/topbar";
import { GoalComposer } from "@/components/dashboard/goal-composer";
import { AgentRoster } from "@/components/dashboard/agent-roster";
import { RunsList } from "@/components/dashboard/runs-list";
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { useProjects, useCreateProject } from "@/hooks/use-projects";
import { useAgents } from "@/hooks/use-agents";
import { useWorkflows } from "@/hooks/use-workflows";

function CreateFirstProject() {
  const [name, setName] = useState("");
  const createProject = useCreateProject();

  return (
    <div className="flex min-h-[70vh] items-center justify-center px-6">
      <Card className="w-full max-w-sm p-6">
        <p className="font-display text-lg font-medium text-text">Name your first workspace</p>
        <p className="mt-1 text-sm text-text-muted">
          MeshPilot seeds it with the full agent roster, ready to take a goal.
        </p>
        <form
          onSubmit={(e) => {
            e.preventDefault();
            if (name.trim()) createProject.mutate({ name: name.trim() });
          }}
          className="mt-4 flex flex-col gap-3"
        >
          <Input
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="Acme Inc."
            autoFocus
          />
          <Button type="submit" disabled={createProject.isPending || !name.trim()}>
            {createProject.isPending ? "Creating…" : "Create workspace"}
          </Button>
        </form>
      </Card>
    </div>
  );
}

export default function DashboardPage() {
  const { data: projects, isLoading: projectsLoading } = useProjects();
  const project = projects?.[0];

  const { data: agents } = useAgents(project?.id);
  const { data: runs } = useWorkflows(project?.id);

  if (projectsLoading) return null;
  if (!project) return <CreateFirstProject />;

  return (
    <>
      <Topbar title={project.name} />
      <div className="mx-auto max-w-4xl space-y-8 px-6 py-8">
        <GoalComposer projectId={project.id} />

        <section>
          <h2 className="mb-3 text-sm font-medium text-text-muted">Agent roster</h2>
          <AgentRoster agents={agents ?? []} />
        </section>

        <section>
          <h2 className="mb-3 text-sm font-medium text-text-muted">Recent runs</h2>
          <RunsList runs={runs ?? []} />
        </section>
      </div>
    </>
  );
}
