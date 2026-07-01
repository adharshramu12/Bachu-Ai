#!/usr/bin/env bash
# Build the BACHU single-binary desktop app (macOS / Linux).
#
#   bash scripts/build-desktop.sh
#
# Output: apps/api/dist/BACHU  (double-click / run — no Python/Node/DB needed)
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"

echo "==> 1/3  Exporting static web UI..."
cd "$root/apps/web"
NEXT_EXPORT=1 NEXT_PUBLIC_API_BASE_URL="http://127.0.0.1:8000" pnpm exec next build

echo "==> 2/3  Installing PyInstaller..."
cd "$root/apps/api"
python -m pip install --quiet "pyinstaller>=6.11.0"

echo "==> 3/3  Bundling single executable..."
python -m PyInstaller --noconfirm bachu.spec

echo ""
echo "==> Done:  $root/apps/api/dist/BACHU"
