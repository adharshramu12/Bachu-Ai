"use client";

import { useState } from "react";
import { Check, Pencil, X } from "lucide-react";

import type { FinalDecision } from "@bachu/types";

import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Textarea } from "@/components/ui/textarea";

export function ApprovalBar({
  decision,
  pending,
  onAction,
}: {
  decision: FinalDecision;
  pending: boolean;
  onAction: (action: "approve" | "reject" | "revise", note?: string) => void;
}) {
  const [revising, setRevising] = useState(false);
  const [note, setNote] = useState("");

  return (
    <Card className="border-primary/40">
      <CardHeader>
        <CardTitle className="text-base">Your approval is required</CardTitle>
        <p className="text-sm text-muted-foreground">{decision.decision}</p>
      </CardHeader>
      <CardContent className="space-y-3">
        {revising ? (
          <div className="space-y-2">
            <Textarea
              placeholder="What should the CEO reconsider?"
              value={note}
              onChange={(e) => setNote(e.target.value)}
            />
            <div className="flex gap-2">
              <Button size="sm" disabled={pending} onClick={() => onAction("revise", note)}>
                Send revision
              </Button>
              <Button size="sm" variant="ghost" onClick={() => setRevising(false)}>
                Cancel
              </Button>
            </div>
          </div>
        ) : (
          <div className="flex flex-wrap gap-2">
            <Button size="sm" disabled={pending} onClick={() => onAction("approve")}>
              <Check /> Approve
            </Button>
            <Button
              size="sm"
              variant="outline"
              disabled={pending}
              onClick={() => setRevising(true)}
            >
              <Pencil /> Ask for revision
            </Button>
            <Button
              size="sm"
              variant="destructive"
              disabled={pending}
              onClick={() => onAction("reject")}
            >
              <X /> Reject
            </Button>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
