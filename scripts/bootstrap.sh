#!/usr/bin/env bash
# One-time local setup: JS deps, env files, Python venv.
set -euo pipefail
cd "$(dirname "$0")/.."

echo "==> Installing JS workspace deps (pnpm)"
pnpm install

echo "==> Seeding env files (if missing)"
[ -f apps/web/.env.local ] || cp apps/web/.env.example apps/web/.env.local
[ -f apps/api/.env ] || cp apps/api/.env.example apps/api/.env

echo "==> Creating Python venv + installing API"
cd apps/api
python -m venv .venv
# shellcheck disable=SC1091
. .venv/bin/activate
pip install -U pip
pip install -e ".[dev]"

echo ""
echo "Done. Next:"
echo "  1) Set DATABASE_URL in apps/api/.env (Supabase) — or run: docker compose -f docker/docker-compose.yml up db"
echo "  2) pnpm api:migrate          # apply migrations"
echo "  3) pnpm api:dev   (terminal A) and  pnpm --filter @bachu/web dev   (terminal B)"
