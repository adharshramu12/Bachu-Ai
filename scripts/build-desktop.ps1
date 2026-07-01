# Build the BACHU single-binary desktop app (Windows).
#
#   pwsh scripts/build-desktop.ps1
#
# Output: apps/api/dist/BACHU.exe  (double-click to run — no Python/Node/DB needed)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot

Write-Host "==> 1/3  Exporting static web UI..."
Push-Location "$root/apps/web"
$env:NEXT_EXPORT = "1"
$env:NEXT_PUBLIC_API_BASE_URL = "http://127.0.0.1:8000"
pnpm exec next build
Pop-Location

Write-Host "==> 2/3  Installing PyInstaller..."
Push-Location "$root/apps/api"
python -m pip install --quiet "pyinstaller>=6.11.0"

Write-Host "==> 3/3  Bundling single executable..."
python -m PyInstaller --noconfirm bachu.spec
Pop-Location

Write-Host ""
Write-Host "==> Done:  $root/apps/api/dist/BACHU.exe"
