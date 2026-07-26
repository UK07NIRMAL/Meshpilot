"use client";

import { useState } from "react";
import Link from "next/link";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { MeshGraphic } from "@/components/visuals/mesh-graphic";
import { useLogin, loginErrorMessage } from "@/hooks/use-auth";

export default function LoginPage() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const login = useLogin();

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    login.mutate({ email, password });
  }

  return (
    <div className="grid min-h-screen grid-cols-1 lg:grid-cols-2">
      <div className="flex flex-col justify-center px-8 py-16 sm:px-16 lg:px-20">
        <div className="mx-auto w-full max-w-sm animate-fade-up">
          <div className="mb-10 flex items-center gap-2">
            <div className="h-2 w-2 rounded-full bg-signal shadow-glow" />
            <span className="font-display text-lg font-semibold tracking-tight">MeshPilot</span>
          </div>

          <h1 className="font-display text-2xl font-semibold text-text">Sign in</h1>
          <p className="mt-2 text-sm text-text-muted">
            Give the mesh a goal. Six agents take it from there.
          </p>

          <form onSubmit={handleSubmit} className="mt-8 space-y-4">
            <div>
              <label htmlFor="email" className="mb-1.5 block text-sm text-text-muted">
                Email
              </label>
              <Input
                id="email"
                type="email"
                autoComplete="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="you@company.com"
              />
            </div>
            <div>
              <label htmlFor="password" className="mb-1.5 block text-sm text-text-muted">
                Password
              </label>
              <Input
                id="password"
                type="password"
                autoComplete="current-password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="••••••••"
              />
            </div>

            {login.isError && (
              <p className="text-sm text-red-400">{loginErrorMessage(login.error)}</p>
            )}

            <Button type="submit" className="w-full" disabled={login.isPending}>
              {login.isPending ? "Signing in…" : "Sign in"}
            </Button>
          </form>

          <p className="mt-6 text-center text-sm text-text-faint">
            No account yet?{" "}
            <Link href="/register" className="text-signal hover:text-signal-bright">
              Create one
            </Link>
          </p>
        </div>
      </div>

      <div className="relative hidden overflow-hidden bg-ink-surface lg:flex lg:items-center lg:justify-center">
        <MeshGraphic className="h-full w-full max-w-md p-12" />
        <div className="pointer-events-none absolute inset-x-0 bottom-0 p-16">
          <p className="font-display text-3xl font-medium leading-snug text-text">
            One goal in.
            <br />
            <span className="text-signal">A finished report out.</span>
          </p>
          <p className="mt-4 max-w-sm text-sm text-text-muted">
            Planner breaks the goal down. Research, Marketing, Sales, Finance, and DevOps
            each take a piece. Report agent ties it together.
          </p>
        </div>
      </div>
    </div>
  );
}
