"use client";

import { Suspense } from "react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { ArrowLeft } from "lucide-react";

import { MissionsSection } from "@/components/mission/missions-section";
import { TopBar } from "@/components/shell/top-bar";
import { Button } from "@/components/ui/button";

// Query-param route (?id=<orgId>) so the app exports to fully static files —
// required for the single-binary desktop build that serves the UI from FastAPI.
function OrganizationView() {
  const orgId = useSearchParams().get("id") ?? "";

  return (
    <>
      <TopBar title="Organization" />
      <div className="flex-1 overflow-auto p-6">
        <div className="mx-auto max-w-6xl space-y-6">
          <Button asChild variant="ghost" size="sm">
            <Link href="/dashboard">
              <ArrowLeft />
              Back to dashboard
            </Link>
          </Button>

          {orgId ? (
            <MissionsSection orgId={orgId} />
          ) : (
            <p className="text-sm text-muted-foreground">No organization selected.</p>
          )}
        </div>
      </div>
    </>
  );
}

export default function OrganizationPage() {
  return (
    <Suspense>
      <OrganizationView />
    </Suspense>
  );
}
