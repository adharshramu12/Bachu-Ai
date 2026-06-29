import type { Metadata } from "next";
import Link from "next/link";
import { ArrowLeft } from "lucide-react";

import { MissionsSection } from "@/components/mission/missions-section";
import { TopBar } from "@/components/shell/top-bar";
import { Button } from "@/components/ui/button";

export const metadata: Metadata = { title: "Organization" };

export default async function OrganizationPage({ params }: { params: Promise<{ orgId: string }> }) {
  const { orgId } = await params;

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

          <MissionsSection orgId={orgId} />
        </div>
      </div>
    </>
  );
}
