"use client";

import { useState } from "react";
import { Send } from "lucide-react";
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { useStartWorkflow } from "@/hooks/use-workflows";

export function GoalComposer({ projectId }: { projectId: string }) {
  const [goal, setGoal] = useState("");
  const startWorkflow = useStartWorkflow(projectId);

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!goal.trim()) return;
    startWorkflow.mutate(goal, { onSuccess: () => setGoal("") });
  }

  return (
    <Card className="p-6">
      <form onSubmit={handleSubmit} className="flex flex-col gap-3">
        <label htmlFor="goal" className="text-sm font-medium text-text-muted">
          What do you want done?
        </label>
        <textarea
          id="goal"
          value={goal}
          onChange={(e) => setGoal(e.target.value)}
          rows={2}
          placeholder="e.g. Launch a referral program: research what competitors offer, draft the campaign copy, and estimate the budget."
          className="w-full resize-none rounded-lg border border-ink-border bg-ink px-3 py-2.5 text-sm text-text placeholder:text-text-faint focus-visible:border-signal/50"
        />
        <div className="flex items-center justify-between">
          <p className="text-xs text-text-faint">
            The planner will break this into subtasks and hand each one to the right agent.
          </p>
          <Button type="submit" disabled={startWorkflow.isPending || !goal.trim()} size="sm">
            {startWorkflow.isPending ? "Launching…" : "Launch"}
            <Send className="h-3.5 w-3.5" strokeWidth={2} />
          </Button>
        </div>
      </form>
    </Card>
  );
}
