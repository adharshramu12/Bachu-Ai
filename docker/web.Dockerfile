# BACHU Web image (pnpm monorepo). Build context = repo root.
FROM node:22-slim AS base
ENV CI=1
RUN corepack enable
WORKDIR /repo

# ---- deps: install with workspace manifests for better layer caching ----
FROM base AS deps
COPY package.json pnpm-workspace.yaml .npmrc turbo.json ./
COPY pnpm-lock.yaml* ./
COPY apps/web/package.json apps/web/package.json
COPY packages/ui/package.json packages/ui/package.json
COPY packages/types/package.json packages/types/package.json
COPY packages/shared/package.json packages/shared/package.json
COPY packages/prompts/package.json packages/prompts/package.json
COPY packages/config/package.json packages/config/package.json
RUN pnpm install

# ---- build ----
FROM base AS build
COPY --from=deps /repo/node_modules ./node_modules
COPY . .
ARG NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
ENV NEXT_PUBLIC_API_BASE_URL=$NEXT_PUBLIC_API_BASE_URL
RUN pnpm --filter @bachu/web build

# ---- runner ----
FROM base AS runner
ENV NODE_ENV=production
COPY --from=build /repo /repo
WORKDIR /repo/apps/web
EXPOSE 3000
CMD ["pnpm", "start"]
