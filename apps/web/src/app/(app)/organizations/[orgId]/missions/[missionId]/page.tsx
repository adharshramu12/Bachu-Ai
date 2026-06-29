import type { Metadata } from "next";
import Link from "next/link";
import { ArrowLeft } from "lucide-react";

import { MissionRunner } from "@/components/mission/mission-runner";
import { TopBar } from "@/components/shell/top-bar";
import { Button } from "@/components/ui/button";

export const metadata: Metadata = { title: "Mission" };

export default async function MissionPage({
  params,
}: {
  params: Promise<{ orgId: string; missionId: string }>;
}) {
  const { orgId, missionId } = await params;

  return (
    <>
      <TopBar title="Mission" />
      <div className="flex-1 overflow-auto p-6">
        <div className="mx-auto max-w-5xl space-y-6">
          <Button asChild variant="ghost" size="sm">
            <Link href={`/organizations/${orgId}`}>
              <ArrowLeft />
              Back to organization
            </Link>
          </Button>

          <MissionRunner missionId={missionId} />
        </div>
      </div>
    </>
  );
}
