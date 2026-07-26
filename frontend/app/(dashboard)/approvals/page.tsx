"use client";

import { Check, X } from "lucide-react";
import { Topbar } from "@/components/layout/topbar";
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { usePendingApprovals, useDecideApproval } from "@/hooks/use-approvals";

export default function ApprovalsPage() {
  const { data: approvals } = usePendingApprovals();
  const decide = useDecideApproval();

  return (
    <>
      <Topbar title="Approvals" />
      <div className="mx-auto max-w-2xl px-6 py-8">
        {!approvals || approvals.length === 0 ? (
          <Card className="p-10 text-center text-sm text-text-faint">
            Nothing waiting on you right now.
          </Card>
        ) : (
          <div className="space-y-3">
            {approvals.map((approval) => (
              <Card key={approval.id} className="flex items-center justify-between gap-4 p-4">
                <div className="min-w-0">
                  <p className="font-mono text-xs text-text-faint">Task {approval.task_id.slice(0, 8)}</p>
                  <p className="mt-0.5 text-sm text-text">Waiting on your approval to proceed</p>
                </div>
                <div className="flex shrink-0 gap-2">
                  <Button
                    size="sm"
                    variant="secondary"
                    onClick={() => decide.mutate({ id: approval.id, decision: "rejected" })}
                    disabled={decide.isPending}
                  >
                    <X className="h-3.5 w-3.5" /> Reject
                  </Button>
                  <Button
                    size="sm"
                    onClick={() => decide.mutate({ id: approval.id, decision: "approved" })}
                    disabled={decide.isPending}
                  >
                    <Check className="h-3.5 w-3.5" /> Approve
                  </Button>
                </div>
              </Card>
            ))}
          </div>
        )}
      </div>
    </>
  );
}
