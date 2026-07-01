"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

import { Logo } from "@bachu/ui";

import { cn } from "@/lib/utils";
import { navItems } from "./nav";

export function AppSidebar() {
  const pathname = usePathname();

  return (
    <aside className="hidden w-60 shrink-0 flex-col border-r border-border bg-card/30 md:flex">
      <Link
        href="/"
        className="flex h-14 items-center gap-2 px-5 text-sm font-semibold tracking-tight"
      >
        <Logo className="h-5 w-5 text-primary" />
        BACHU
      </Link>

      <nav className="flex flex-1 flex-col gap-1 px-3 py-2">
        {navItems.map((item) => {
          const active = item.enabled && pathname.startsWith(item.href);
          const content = (
            <span
              className={cn(
                "flex items-center gap-3 rounded-md border border-transparent px-3 py-2 text-sm transition-colors",
                active
                  ? "border-primary/20 bg-primary/10 text-primary"
                  : "text-muted-foreground hover:bg-accent/60 hover:text-foreground",
                !item.enabled && "cursor-not-allowed opacity-50 hover:bg-transparent",
              )}
            >
              <item.icon className="h-4 w-4" />
              <span className="flex-1">{item.label}</span>
              {item.hint ? (
                <span className="rounded bg-muted px-1.5 py-0.5 text-[10px] uppercase tracking-wide text-muted-foreground">
                  {item.hint}
                </span>
              ) : null}
            </span>
          );

          return item.enabled ? (
            <Link key={item.label} href={item.href}>
              {content}
            </Link>
          ) : (
            <div key={item.label} aria-disabled>
              {content}
            </div>
          );
        })}
      </nav>

      <div className="px-5 py-4 text-[11px] text-muted-foreground">Foundation · v0.1.0</div>
    </aside>
  );
}
