# One-time local setup (Windows): JS deps, env files, Python venv.
$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")

Write-Host "==> Installing JS workspace deps (pnpm)"
pnpm install

Write-Host "==> Seeding env files (if missing)"
if (-not (Test-Path apps/web/.env.local)) { Copy-Item apps/web/.env.example apps/web/.env.local }
if (-not (Test-Path apps/api/.env)) { Copy-Item apps/api/.env.example apps/api/.env }

Write-Host "==> Creating Python venv + installing API"
Set-Location apps/api
python -m venv .venv
& .venv/Scripts/Activate.ps1
python -m pip install -U pip
pip install -e ".[dev]"

Write-Host ""
Write-Host "Done. Next:"
Write-Host "  1) Set DATABASE_URL in apps/api/.env (Supabase), or: docker compose -f docker/docker-compose.yml up db"
Write-Host "  2) pnpm api:migrate"
Write-Host "  3) pnpm api:dev   (terminal A)  and  pnpm --filter @bachu/web dev   (terminal B)"
