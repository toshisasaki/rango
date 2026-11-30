# Verification Script for Rango (Backend + Frontend)
$ErrorActionPreference = "Stop"

Write-Host "=== 1. Checking Backend (Ruff & Pytest) ===" -ForegroundColor Cyan
Set-Location "$PSScriptRoot\..\backend"
& .\.venv\Scripts\ruff.exe check .
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

& .\.venv\Scripts\pytest.exe
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "=== 2. Checking Frontend (ESLint, Vitest & Build) ===" -ForegroundColor Cyan
Set-Location "$PSScriptRoot\..\frontend"
npm run lint
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

npm run test
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

npm run build
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Set-Location "$PSScriptRoot\.."
Write-Host "=== ALL CHECKS PASSED SUCCESSFULLY ===" -ForegroundColor Green
