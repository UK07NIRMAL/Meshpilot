import { Check, Loader2, X } from "lucide-react";
import { cn } from "@/lib/utils";
import type { Task } from "@/lib/api/types";

function StepIcon({ status }: { status: Task["status"] }) {
  if (status === "completed") return <Check className="h-3.5 w-3.5" strokeWidth={2.5} />;
  if (status === "failed") return <X className="h-3.5 w-3.5" strokeWidth={2.5} />;
  if (status === "in_progress" || status === "pending")
    return <Loader2 className="h-3.5 w-3.5 animate-spin" strokeWidth={2.5} />;
  return <span className="h-1.5 w-1.5 rounded-full bg-current" />;
}

export function ExecutionTimeline({ tasks, runStatus }: { tasks: Task[]; runStatus: string }) {
  if (tasks.length === 0) {
    return (
      <p className="text-sm text-text-faint">
        {runStatus === "pending" || runStatus === "running"
          ? "The planner is breaking this down…"
          : "No subtasks."}
      </p>
    );
  }

  return (
    <ol className="relative">
      {tasks.map((task, i) => {
        const isLast = i === tasks.length - 1;
        const isDone = task.status === "completed";
        const isFailed = task.status === "failed";
        const isActive = task.status === "pending" || task.status === "in_progress";

        return (
          <li key={task.id} className="relative pb-8 pl-9 last:pb-0">
            {!isLast && (
              <span
                className={cn(
                  "absolute left-[11px] top-6 h-full w-px",
                  isDone ? "bg-signal/40" : "bg-ink-border"
                )}
              />
            )}
            <span
              className={cn(
                "absolute left-0 top-0 flex h-6 w-6 items-center justify-center rounded-full border",
                isDone && "border-signal/40 bg-signal/15 text-signal",
                isFailed && "border-red-500/40 bg-red-500/15 text-red-400",
                isActive && "border-alert/40 bg-alert/15 text-alert",
                !isDone && !isFailed && !isActive && "border-ink-border bg-ink-raised text-text-faint"
              )}
            >
              <StepIcon status={task.status} />
            </span>

            <div className="flex items-center gap-2">
              <p className="text-sm text-text">{task.title}</p>
            </div>
            {task.output?.content && (
              <p className="mt-1.5 whitespace-pre-wrap text-sm text-text-muted">
                {task.output.content}
              </p>
            )}
          </li>
        );
      })}
    </ol>
  );
}
