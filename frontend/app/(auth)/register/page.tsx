"use client";

import { useState } from "react";
import Link from "next/link";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { MeshGraphic } from "@/components/visuals/mesh-graphic";
import { useRegister, loginErrorMessage } from "@/hooks/use-auth";

export default function RegisterPage() {
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const register = useRegister();

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    register.mutate({ email, password, full_name: fullName || undefined });
  }

  return (
    <div className="grid min-h-screen grid-cols-1 lg:grid-cols-2">
      <div className="flex flex-col justify-center px-8 py-16 sm:px-16 lg:px-20">
        <div className="mx-auto w-full max-w-sm animate-fade-up">
          <div className="mb-10 flex items-center gap-2">
            <div className="h-2 w-2 rounded-full bg-signal shadow-glow" />
            <span className="font-display text-lg font-semibold tracking-tight">MeshPilot</span>
          </div>

          <h1 className="font-display text-2xl font-semibold text-text">Create your workspace</h1>
          <p className="mt-2 text-sm text-text-muted">Takes a minute. No credit card.</p>

          <form onSubmit={handleSubmit} className="mt-8 space-y-4">
            <div>
              <label htmlFor="name" className="mb-1.5 block text-sm text-text-muted">
                Name
              </label>
              <Input id="name" value={fullName} onChange={(e) => setFullName(e.target.value)} placeholder="Ada Lovelace" />
            </div>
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
                autoComplete="new-password"
                required
                minLength={8}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="At least 8 characters"
              />
            </div>

            {register.isError && (
              <p className="text-sm text-red-400">{loginErrorMessage(register.error)}</p>
            )}

            <Button type="submit" className="w-full" disabled={register.isPending}>
              {register.isPending ? "Creating account…" : "Create account"}
            </Button>
          </form>

          <p className="mt-6 text-center text-sm text-text-faint">
            Already have a workspace?{" "}
            <Link href="/login" className="text-signal hover:text-signal-bright">
              Sign in
            </Link>
          </p>
        </div>
      </div>

      <div className="relative hidden overflow-hidden bg-ink-surface lg:flex lg:items-center lg:justify-center">
        <MeshGraphic className="h-full w-full max-w-md p-12" />
        <div className="pointer-events-none absolute inset-x-0 bottom-0 p-16">
          <p className="font-display text-3xl font-medium leading-snug text-text">
            Seven agents.
            <br />
            <span className="text-signal">One workspace.</span>
          </p>
          <p className="mt-4 max-w-sm text-sm text-text-muted">
            Every new workspace comes seeded with a full agent roster, ready for its first goal.
          </p>
        </div>
      </div>
    </div>
  );
}
