import { cn } from "@/lib/utils";
import type { TaskStatus, WorkflowStatus } from "@/lib/api/types";

type Status = WorkflowStatus | TaskStatus;

const STATUS_STYLES: Record<Status, string> = {
  pending: "bg-text-faint/15 text-text-muted",
  running: "bg-signal/15 text-signal",
  in_progress: "bg-signal/15 text-signal",
  blocked: "bg-alert/15 text-alert",
  completed: "bg-signal/15 text-signal-bright",
  failed: "bg-red-500/15 text-red-400",
  cancelled: "bg-text-faint/15 text-text-muted",
};

const STATUS_LABELS: Record<Status, string> = {
  pending: "Pending",
  running: "Running",
  in_progress: "In progress",
  blocked: "Needs approval",
  completed: "Completed",
  failed: "Failed",
  cancelled: "Cancelled",
};

export function StatusBadge({ status }: { status: Status }) {
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-xs font-medium",
        STATUS_STYLES[status]
      )}
    >
      <span className="h-1.5 w-1.5 rounded-full bg-current" />
      {STATUS_LABELS[status]}
    </span>
  );
}
