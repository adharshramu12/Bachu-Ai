import Link from "next/link";

import { Logo } from "@bachu/ui";

import { Badge } from "@/components/ui/badge";

export function TopBar({ title }: { title: string }) {
  return (
    <header className="flex h-14 items-center justify-between gap-4 border-b border-border px-5">
      <div className="flex items-center gap-3">
        <Link href="/" className="flex items-center gap-2 md:hidden">
          <Logo className="h-5 w-5 text-primary" />
        </Link>
        <h1 className="text-sm font-medium tracking-tight">{title}</h1>
      </div>
      <Badge variant="muted">Cerebras × Gemma 4</Badge>
    </header>
  );
}
