# Rango Project Guidelines

## Commit Hygiene

- **Make granular, atomic commits as you go.** Commit each completed logical unit or phase before starting the next one rather than batching unrelated changes into a single commit at the end.
- **Keep every commit in a working, verified state.** Run the relevant linter and test suite before committing (`./scripts/check.sh` on Linux/macOS or `.\scripts\check.ps1` on Windows).
- **Use Conventional Commits** (e.g., `fix(db): ...`, `feat(api): ...`, `feat(ui): ...`, `chore(tooling): ...`).
- Avoid combining database migrations, backend endpoints, frontend UI changes, and tooling/CI updates into one commit unless establishing an initial scaffold.

## Verification

- **Backend:** `cd backend && .venv/bin/ruff check . && .venv/bin/pytest`
- **Frontend:** `cd frontend && npm run lint && npm run test && npm run build`
- **Full suite:** `./scripts/check.sh`
