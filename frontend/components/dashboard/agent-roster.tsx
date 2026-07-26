import { Compass, Search, Megaphone, Handshake, Landmark, FileText, Server } from "lucide-react";
import { Card } from "@/components/ui/card";
import type { AgentType } from "@/lib/api/types";
import type { Agent } from "@/hooks/use-agents";

const AGENT_META: Record<AgentType, { icon: typeof Compass; blurb: string }> = {
  planner: { icon: Compass, blurb: "Breaks the goal into subtasks" },
  research: { icon: Search, blurb: "Gathers and summarizes information" },
  marketing: { icon: Megaphone, blurb: "Copy, positioning, campaigns" },
  sales: { icon: Handshake, blurb: "Outreach and deal communication" },
  finance: { icon: Landmark, blurb: "Budgets, pricing, cost analysis" },
  report: { icon: FileText, blurb: "Synthesizes the final deliverable" },
  devops: { icon: Server, blurb: "Deployment and infrastructure" },
};

export function AgentRoster({ agents }: { agents: Agent[] }) {
  return (
    <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-4">
      {agents.map((agent) => {
        const meta = AGENT_META[agent.type];
        const Icon = meta.icon;
        return (
          <Card key={agent.id} className="p-4">
            <div className="flex items-start gap-3">
              <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-ink-raised text-signal">
                <Icon className="h-4 w-4" strokeWidth={1.75} />
              </div>
              <div className="min-w-0">
                <p className="truncate text-sm font-medium text-text">{agent.name}</p>
                <p className="mt-0.5 text-xs text-text-faint">{meta.blurb}</p>
              </div>
            </div>
          </Card>
        );
      })}
    </div>
  );
}
