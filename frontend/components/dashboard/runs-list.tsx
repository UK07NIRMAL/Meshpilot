import Link from "next/link";
import { Card } from "@/components/ui/card";
import { StatusBadge } from "@/components/ui/status-badge";
import type { WorkflowRun } from "@/lib/api/types";

function timeAgo(iso: string): string {
  const seconds = Math.floor((Date.now() - new Date(iso).getTime()) / 1000);
  if (seconds < 60) return "just now";
  const minutes = Math.floor(seconds / 60);
  if (minutes < 60) return `${minutes}m ago`;
  const hours = Math.floor(minutes / 60);
  if (hours < 24) return `${hours}h ago`;
  return `${Math.floor(hours / 24)}d ago`;
}

export function RunsList({ runs }: { runs: WorkflowRun[] }) {
  if (runs.length === 0) {
    return (
      <Card className="flex flex-col items-center justify-center gap-1 p-10 text-center">
        <p className="text-sm font-medium text-text">No runs yet</p>
        <p className="text-sm text-text-faint">Give the mesh a goal above to start your first run.</p>
      </Card>
    );
  }

  return (
    <Card className="divide-y divide-ink-border overflow-hidden p-0">
      {runs.map((run) => (
        <Link
          key={run.id}
          href={`/runs/${run.id}`}
          className="flex items-center justify-between gap-4 px-5 py-3.5 transition-colors hover:bg-ink-raised"
        >
          <p className="min-w-0 truncate text-sm text-text">{run.goal}</p>
          <div className="flex shrink-0 items-center gap-3">
            <span className="font-mono text-xs text-text-faint">{timeAgo(run.created_at)}</span>
            <StatusBadge status={run.status} />
          </div>
        </Link>
      ))}
    </Card>
  );
}
