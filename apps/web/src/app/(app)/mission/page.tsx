"use client";

import { Suspense } from "react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { ArrowLeft } from "lucide-react";

import { MissionRunner } from "@/components/mission/mission-runner";
import { TopBar } from "@/components/shell/top-bar";
import { Button } from "@/components/ui/button";

// Query-param route (?id=<missionId>&org=<orgId>) — keeps the app statically
// exportable for the single-binary desktop build.
function MissionView() {
  const params = useSearchParams();
  const missionId = params.get("id") ?? "";
  const orgId = params.get("org") ?? "";

  return (
    <>
      <TopBar title="Mission" />
      <div className="flex-1 overflow-auto p-6">
        <div className="mx-auto max-w-5xl space-y-6">
          <Button asChild variant="ghost" size="sm">
            <Link href={orgId ? `/organization?id=${orgId}` : "/dashboard"}>
              <ArrowLeft />
              Back to organization
            </Link>
          </Button>

          {missionId ? (
            <MissionRunner missionId={missionId} />
          ) : (
            <p className="text-sm text-muted-foreground">No mission selected.</p>
          )}
        </div>
      </div>
    </>
  );
}

export default function MissionPage() {
  return (
    <Suspense>
      <MissionView />
    </Suspense>
  );
}
