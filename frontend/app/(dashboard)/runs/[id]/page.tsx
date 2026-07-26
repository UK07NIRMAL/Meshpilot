"use client";

import { useParams } from "next/navigation";
import { Topbar } from "@/components/layout/topbar";
import { Card } from "@/components/ui/card";
import { StatusBadge } from "@/components/ui/status-badge";
import { ExecutionTimeline } from "@/components/dashboard/execution-timeline";
import { ActivityLog } from "@/components/dashboard/activity-log";
import { useWorkflow, useWorkflowTasks, useWorkflowReport } from "@/hooks/use-workflows";
import { useWorkflowLogs } from "@/hooks/use-logs";

export default function RunDetailPage() {
  const { id } = useParams<{ id: string }>();
  const { data: run } = useWorkflow(id);
  const isActive = run?.status === "running" || run?.status === "pending";
  const { data: tasks } = useWorkflowTasks(id, { isActive });
  const { data: reportData } = useWorkflowReport(id);
  const { data: logs } = useWorkflowLogs(id, { isActive });

  const subtasks = tasks?.filter((t) => t.parent_task_id !== null) ?? [];

  return (
    <>
      <Topbar title="Run detail" />
      <div className="mx-auto max-w-4xl space-y-8 px-6 py-8">
        {run && (
          <Card className="p-5">
            <div className="flex items-start justify-between gap-4">
              <div className="min-w-0">
                <p className="font-mono text-xs text-text-faint">{run.id}</p>
                <p className="mt-1 text-base text-text">{run.goal}</p>
              </div>
              <StatusBadge status={run.status} />
            </div>
          </Card>
        )}

        <section>
          <h2 className="mb-4 text-sm font-medium text-text-muted">Execution timeline</h2>
          <Card className="p-6">
            <ExecutionTimeline tasks={subtasks} runStatus={run?.status ?? "pending"} />
          </Card>
        </section>

        {reportData?.report && (
          <section>
            <h2 className="mb-3 text-sm font-medium text-text-muted">Final report</h2>
            <Card className="p-5">
              <p className="whitespace-pre-wrap text-sm leading-relaxed text-text">
                {reportData.report}
              </p>
            </Card>
          </section>
        )}

        <section>
          <h2 className="mb-3 text-sm font-medium text-text-muted">Activity log</h2>
          <Card className="p-5">
            <ActivityLog logs={logs ?? []} />
          </Card>
        </section>
      </div>
    </>
  );
}
