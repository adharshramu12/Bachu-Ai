# BACHU Web

Next.js 15 + React 19 app (foundation shell).

## Run locally

```bash
pnpm install                 # from the repo root
cp apps/web/.env.example apps/web/.env.local
pnpm --filter @bachu/web dev # http://localhost:3000
```

## Layout

```
src/
  app/
    layout.tsx            root layout (dark-first, fonts, providers)
    page.tsx              landing
    (app)/                authenticated app shell (sidebar + topbar)
      dashboard/          org dashboard + live system status
      organizations/[orgId]/                 organization shell
      organizations/[orgId]/missions/[missionId]/  mission shell
    health/route.ts       frontend health endpoint
  components/
    ui/                   shadcn primitives (button, card, badge, input, …)
    shell/                sidebar, top bar, status, placeholders
    dashboard/            organizations panel + create form (RHF + Zod)
    marketing/            landing hero (Framer Motion)
  hooks/                  TanStack Query hooks
  lib/                    cn, typed env (Zod), typed API client
  stores/                Zustand UI store
```

## Notes

- The typed API client (`lib/api-client.ts`) uses shared routes (`@bachu/shared`)
  and shared types (`@bachu/types`) — one contract, no magic strings.
- Dark-first: the document ships with `class="dark"`. Reduced-motion is honored.
- Deliberately minimal: no React Flow dashboards, no agent UI — those land in the
  AI orchestration phase (Prompt 3).
