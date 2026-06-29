"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { Inbox, Rocket } from "lucide-react";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Skeleton } from "@/components/ui/skeleton";
import { Textarea } from "@/components/ui/textarea";
import { useCreateMission, useMissions } from "@/hooks/use-missions";

const schema = z.object({
  title: z.string().min(1, "Title is required").max(200),
  goal: z.string().max(4000).optional(),
});
type Values = z.infer<typeof schema>;

export function MissionsSection({ orgId }: { orgId: string }) {
  const router = useRouter();
  const missions = useMissions(orgId);
  const create = useCreateMission(orgId);
  const {
    register,
    handleSubmit,
    reset,
    formState: { errors },
  } = useForm<Values>({ resolver: zodResolver(schema), defaultValues: { title: "", goal: "" } });

  const onSubmit = handleSubmit(async (values) => {
    const mission = await create.mutateAsync({
      title: values.title,
      goal: values.goal || undefined,
    });
    reset();
    router.push(`/organizations/${orgId}/missions/${mission.id}`);
  });

  return (
    <div className="grid gap-6 lg:grid-cols-2">
      <Card>
        <CardHeader>
          <CardTitle className="text-base">New mission</CardTitle>
          <CardDescription>
            Give the organization a goal. It will plan, debate, and decide.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={onSubmit} className="space-y-3">
            <div>
              <Input
                placeholder="Mission title"
                aria-label="Mission title"
                {...register("title")}
              />
              {errors.title ? (
                <p className="mt-1 text-xs text-red-400">{errors.title.message}</p>
              ) : null}
            </div>
            <Textarea
              placeholder="Describe the goal (e.g. Launch our API product in Q3)"
              {...register("goal")}
            />
            {create.isError ? (
              <p className="text-xs text-red-400">{(create.error as Error).message}</p>
            ) : null}
            <Button type="submit" disabled={create.isPending}>
              <Rocket /> {create.isPending ? "Creating…" : "Create mission"}
            </Button>
          </form>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle className="text-base">Missions</CardTitle>
          <CardDescription>Open a mission to run it and watch the org work.</CardDescription>
        </CardHeader>
        <CardContent>
          {missions.isLoading ? (
            <div className="space-y-2">
              <Skeleton className="h-12 w-full" />
              <Skeleton className="h-12 w-full" />
            </div>
          ) : missions.isError ? (
            <p className="text-sm text-red-400">{(missions.error as Error).message}</p>
          ) : !missions.data || missions.data.length === 0 ? (
            <div className="flex flex-col items-center gap-2 rounded-lg border border-dashed border-border py-10 text-center">
              <Inbox className="h-6 w-6 text-muted-foreground" />
              <p className="text-sm font-medium">No missions yet</p>
              <p className="text-xs text-muted-foreground">Create one to get started.</p>
            </div>
          ) : (
            <ul className="divide-y divide-border overflow-hidden rounded-lg border border-border">
              {missions.data.map((m) => (
                <li key={m.id}>
                  <Link
                    href={`/organizations/${orgId}/missions/${m.id}`}
                    className="flex items-center justify-between p-3 transition-colors hover:bg-accent/50"
                  >
                    <div>
                      <p className="text-sm font-medium">{m.title}</p>
                      {m.goal ? (
                        <p className="line-clamp-1 text-xs text-muted-foreground">{m.goal}</p>
                      ) : null}
                    </div>
                    <Badge variant="muted">{m.status.replace("_", " ")}</Badge>
                  </Link>
                </li>
              ))}
            </ul>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
