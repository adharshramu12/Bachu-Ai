#!/usr/bin/env bash
# Run the same checks CI runs, locally. Mirrors .github/workflows/ci.yml.
set -euo pipefail
cd "$(dirname "$0")/.."

echo "== JS: lint, typecheck, build =="
pnpm run lint
pnpm run typecheck
pnpm run build

echo "== JS: format check =="
pnpm run format:check

echo "== API: ruff, mypy, pytest =="
cd apps/api
ruff check .
ruff format --check .
mypy app
pytest
