#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

echo "=== 1. Checking Backend (Ruff & Pytest) ==="
cd "$ROOT_DIR/backend"
if [ -x ".venv/bin/ruff" ]; then
  .venv/bin/ruff check .
  .venv/bin/pytest
else
  ruff check .
  pytest
fi

echo "=== 2. Checking Frontend (ESLint, Vitest & Build) ==="
cd "$ROOT_DIR/frontend"
npm run lint
npm run test
npm run build

echo "=== ALL CHECKS PASSED SUCCESSFULLY ==="
