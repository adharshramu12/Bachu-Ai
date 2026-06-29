import type { Metadata } from "next";

import { OrganizationsPanel } from "@/components/dashboard/organizations-panel";
import { SystemStatus } from "@/components/shell/system-status";
import { TopBar } from "@/components/shell/top-bar";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";

export const metadata: Metadata = { title: "Dashboard" };

export default function DashboardPage() {
  return (
    <>
      <TopBar title="Dashboard" />
      <div className="flex-1 overflow-auto p-6">
        <div className="mx-auto grid max-w-6xl gap-6 lg:grid-cols-3">
          <div className="space-y-6 lg:col-span-2">
            <OrganizationsPanel />
          </div>
          <div className="space-y-6">
            <SystemStatus />
            <Card className="bg-card/50">
              <CardHeader>
                <CardTitle className="text-base">How it works</CardTitle>
                <CardDescription>Open an organization and give it a mission.</CardDescription>
              </CardHeader>
              <CardContent className="space-y-2 text-sm text-muted-foreground">
                <p>Each mission runs a real organization, live:</p>
                <ul className="list-disc space-y-1 pl-5 text-xs">
                  <li>CEO plans &amp; briefs every department</li>
                  <li>Six roles reason in parallel on Cerebras</li>
                  <li>A boardroom debate, then a final decision</li>
                  <li>Your approval, an executive report &amp; saved memory</li>
                </ul>
              </CardContent>
            </Card>
          </div>
        </div>
      </div>
    </>
  );
}
