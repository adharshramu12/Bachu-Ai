import Link from "next/link";
import { Brain, GitBranch, MessagesSquare, Network } from "lucide-react";

import { Logo } from "@bachu/ui";

import { Hero } from "@/components/marketing/hero";
import { Button } from "@/components/ui/button";
import { Card, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";

const pillars = [
  {
    icon: Network,
    title: "Organizations",
    body: "Create a structured org of departments and roles — the unit of work, not a single agent.",
  },
  {
    icon: MessagesSquare,
    title: "Collaborate & debate",
    body: "Departments reason in parallel and debate to a decision — streamed live, step by step.",
  },
  {
    icon: Brain,
    title: "Remember",
    body: "Each mission's decision and report are saved as organizational memory the org reuses.",
  },
  {
    icon: GitBranch,
    title: "Evolve",
    body: "Outcomes inform the organization over time. (On the roadmap.)",
  },
];

export default function LandingPage() {
  return (
    <div className="relative min-h-dvh">
      {/* Subtle ambient glow */}
      <div
        aria-hidden
        className="pointer-events-none absolute inset-0 [background:radial-gradient(circle_at_50%_-10%,rgba(232,183,80,0.14),transparent_55%)]"
      />

      <header className="relative mx-auto flex max-w-6xl items-center justify-between px-6 py-5">
        <Link href="/" className="flex items-center gap-2 text-sm font-semibold tracking-tight">
          <Logo className="h-5 w-5 text-primary" />
          BACHU
        </Link>
        <Button asChild variant="ghost" size="sm">
          <Link href="/dashboard">Open app</Link>
        </Button>
      </header>

      <main className="relative">
        <Hero />

        <section className="mx-auto grid max-w-5xl gap-4 px-6 pb-24 sm:grid-cols-2 lg:grid-cols-4">
          {pillars.map((p) => (
            <Card key={p.title} className="bg-card/50">
              <CardHeader>
                <p.icon className="mb-3 h-5 w-5 text-primary" />
                <CardTitle className="text-base">{p.title}</CardTitle>
                <CardDescription>{p.body}</CardDescription>
              </CardHeader>
            </Card>
          ))}
        </section>
      </main>

      <footer className="relative mx-auto max-w-6xl px-6 py-8 text-xs text-muted-foreground">
        BACHU · Open-source · The First Living Organization Platform.
      </footer>
    </div>
  );
}
