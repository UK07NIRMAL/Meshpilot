import { cn } from "@/lib/utils";
import type { LogEntry } from "@/hooks/use-logs";

const LEVEL_STYLES: Record<LogEntry["level"], string> = {
  debug: "text-text-faint",
  info: "text-text-muted",
  warning: "text-alert",
  error: "text-red-400",
};

function formatTime(iso: string): string {
  return new Date(iso).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", second: "2-digit" });
}

export function ActivityLog({ logs }: { logs: LogEntry[] }) {
  if (logs.length === 0) {
    return <p className="text-sm text-text-faint">No activity yet.</p>;
  }

  return (
    <div className="space-y-1.5 font-mono text-xs">
      {logs.map((entry) => (
        <div key={entry.id} className="flex gap-3">
          <span className="shrink-0 text-text-faint">{formatTime(entry.created_at)}</span>
          <span className={cn("shrink-0 uppercase", LEVEL_STYLES[entry.level])}>{entry.level}</span>
          <span className="text-text-muted">{entry.message}</span>
        </div>
      ))}
    </div>
  );
}
