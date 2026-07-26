"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { LayoutGrid, GitBranch, Users, Bell, CheckSquare } from "lucide-react";
import { cn } from "@/lib/utils";

const NAV_ITEMS = [
  { href: "/", label: "Overview", icon: LayoutGrid },
  { href: "/runs", label: "Runs", icon: GitBranch },
  { href: "/agents", label: "Agents", icon: Users },
  { href: "/approvals", label: "Approvals", icon: CheckSquare },
  { href: "/notifications", label: "Notifications", icon: Bell },
];

export function Sidebar() {
  const pathname = usePathname();

  return (
    <aside className="flex h-screen w-56 flex-col border-r border-ink-border bg-ink-surface px-3 py-5">
      <div className="mb-8 flex items-center gap-2 px-2">
        <div className="h-2 w-2 rounded-full bg-signal shadow-glow" />
        <span className="font-display text-base font-semibold tracking-tight">MeshPilot</span>
      </div>

      <nav className="flex flex-col gap-1">
        {NAV_ITEMS.map(({ href, label, icon: Icon }) => {
          const active = pathname === href;
          return (
            <Link
              key={href}
              href={href}
              className={cn(
                "flex items-center gap-2.5 rounded-lg px-3 py-2 text-sm transition-colors",
                active
                  ? "bg-ink-raised text-text"
                  : "text-text-muted hover:bg-ink-raised hover:text-text"
              )}
            >
              <Icon className="h-4 w-4" strokeWidth={1.75} />
              {label}
            </Link>
          );
        })}
      </nav>
    </aside>
  );
}
