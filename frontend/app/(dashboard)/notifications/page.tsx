"use client";

import { Topbar } from "@/components/layout/topbar";
import { Card } from "@/components/ui/card";
import { useNotifications, useMarkNotificationRead } from "@/hooks/use-notifications";

const TYPE_LABELS: Record<string, string> = {
  "workflow_run.completed": "Run completed",
  "workflow_run.failed": "Run failed",
};

function timeAgo(iso: string): string {
  const seconds = Math.floor((Date.now() - new Date(iso).getTime()) / 1000);
  if (seconds < 60) return "just now";
  const minutes = Math.floor(seconds / 60);
  if (minutes < 60) return `${minutes}m ago`;
  return `${Math.floor(minutes / 60)}h ago`;
}

export default function NotificationsPage() {
  const { data: notifications } = useNotifications();
  const markRead = useMarkNotificationRead();

  return (
    <>
      <Topbar title="Notifications" />
      <div className="mx-auto max-w-2xl px-6 py-8">
        {!notifications || notifications.length === 0 ? (
          <Card className="p-10 text-center text-sm text-text-faint">
            Nothing yet. You&apos;ll hear from the mesh when a run finishes.
          </Card>
        ) : (
          <Card className="divide-y divide-ink-border overflow-hidden p-0">
            {notifications.map((n) => (
              <button
                key={n.id}
                onClick={() => !n.read_at && markRead.mutate(n.id)}
                className="flex w-full items-center justify-between gap-4 px-5 py-3.5 text-left transition-colors hover:bg-ink-raised"
              >
                <div className="flex items-center gap-2.5">
                  {!n.read_at && <span className="h-1.5 w-1.5 shrink-0 rounded-full bg-signal" />}
                  <span className={n.read_at ? "text-sm text-text-muted" : "text-sm text-text"}>
                    {TYPE_LABELS[n.type] ?? n.type}
                  </span>
                </div>
                <span className="shrink-0 font-mono text-xs text-text-faint">
                  {timeAgo(n.created_at)}
                </span>
              </button>
            ))}
          </Card>
        )}
      </div>
    </>
  );
}
