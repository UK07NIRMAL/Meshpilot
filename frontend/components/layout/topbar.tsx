"use client";

import { LogOut } from "lucide-react";
import { useAuthStore } from "@/lib/stores/auth-store";
import { useRouter } from "next/navigation";

export function Topbar({ title }: { title: string }) {
  const user = useAuthStore((s) => s.user);
  const clearSession = useAuthStore((s) => s.clearSession);
  const router = useRouter();

  return (
    <header className="flex h-16 items-center justify-between border-b border-ink-border px-6">
      <h1 className="font-display text-lg font-medium text-text">{title}</h1>

      <div className="flex items-center gap-4">
        {user && <span className="text-sm text-text-muted">{user.full_name ?? user.email}</span>}
        <button
          onClick={() => {
            clearSession();
            router.push("/login");
          }}
          className="flex items-center gap-1.5 rounded-lg px-2 py-1.5 text-sm text-text-muted hover:bg-ink-raised hover:text-text"
          aria-label="Sign out"
        >
          <LogOut className="h-4 w-4" strokeWidth={1.75} />
        </button>
      </div>
    </header>
  );
}
