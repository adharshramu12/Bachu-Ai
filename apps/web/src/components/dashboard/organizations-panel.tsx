"use client";

import Link from "next/link";
import { AlertCircle, Building2, Inbox } from "lucide-react";

import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { useOrganizations } from "@/hooks/use-organizations";
import { CreateOrganizationForm } from "./create-organization-form";

export function OrganizationsPanel() {
  const { data, isLoading, isError, error } = useOrganizations();

  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-base">Organizations</CardTitle>
        <CardDescription>
          Create an organization. Departments, missions, and intelligence arrive in the AI phase.
        </CardDescription>
      </CardHeader>
      <CardContent className="space-y-4">
        <CreateOrganizationForm />

        {isLoading ? (
          <div className="space-y-2">
            <Skeleton className="h-12 w-full" />
            <Skeleton className="h-12 w-full" />
          </div>
        ) : isError ? (
          <State
            icon={AlertCircle}
            title="Couldn't reach the API"
            body={`${(error as Error).message}. Is the API running on the configured base URL?`}
          />
        ) : !data || data.length === 0 ? (
          <State
            icon={Inbox}
            title="No organizations yet"
            body="Create your first organization above to get started."
          />
        ) : (
          <ul className="divide-y divide-border overflow-hidden rounded-lg border border-border">
            {data.map((org) => (
              <li key={org.id}>
                <Link
                  href={`/organizations/${org.id}`}
                  className="flex items-center justify-between p-3 transition-colors hover:bg-accent/50"
                >
                  <div className="flex items-center gap-3">
                    <span className="flex h-8 w-8 items-center justify-center rounded-md bg-primary/10 text-primary">
                      <Building2 className="h-4 w-4" />
                    </span>
                    <div>
                      <p className="text-sm font-medium">{org.name}</p>
                      <p className="font-mono text-xs text-muted-foreground">/{org.slug}</p>
                    </div>
                  </div>
                  <Badge variant="muted">{org.status}</Badge>
                </Link>
              </li>
            ))}
          </ul>
        )}
      </CardContent>
    </Card>
  );
}

function State({ icon: Icon, title, body }: { icon: typeof Inbox; title: string; body: string }) {
  return (
    <div className="flex flex-col items-center gap-2 rounded-lg border border-dashed border-border py-10 text-center">
      <Icon className="h-6 w-6 text-muted-foreground" />
      <p className="text-sm font-medium">{title}</p>
      <p className="max-w-sm text-xs text-muted-foreground">{body}</p>
    </div>
  );
}
