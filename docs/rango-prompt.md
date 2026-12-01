# AGENT INSTRUCTION: Self-Hosted Meal & Grocery Planner Implementation

You are an expert full-stack developer tasked with building a self-hosted, offline-first Web Application & PWA for a Meal & Grocery Planner containerized for a home NAS.

## Core Directives & Quality Standards
1. STRICT COMMIT HYGIENE:
   - Make small, self-contained commits.
   - Every commit MUST represent a working, tested state.
   - DO NOT combine backend endpoints, frontend components, and database migrations in a single massive commit unless establishing the initial scaffold.
2. TESTING & LINTING REQUIREMENT:
   - Run linter and full test suite BEFORE EVERY SINGLE COMMIT.
   - If tests fail or linter errors exist, FIX THEM before committing.
3. FOLLOW THE ROADMAP:
   - Complete tasks in sequence using the provided checklist.
   - Mark items complete `[x]` as you finish them.

---

## Technical Stack Requirements
- Backend: Python (FastAPI + Pydantic v2 + SQLAlchemy 2 + Alembic)
- Database: SQLite3 with WAL mode, `PRAGMA foreign_keys=ON`, `synchronous=NORMAL`, and `busy_timeout=5000`
- Frontend: Vue 3 + TypeScript + Tailwind CSS v4 + Pinia + Vue I18n + Lucide + Vite + Workbox PWA (`idb-keyval`)
- Containerization: Multi-stage non-root `Dockerfile` + `docker-compose.yml`

---

## Mandatory Feature Blueprint

1. Recipe Management:
   - CRUD recipes with title, description, instructions (Markdown with safe cooking view), prep/cook times.
   - Dynamic tag assignment: Audience tags (`Adult`, `Baby`, `Child`) and custom search tags (`Vegetarian`, `Quick`, etc.).
   - Ingredients mapping with display text amounts.

2. Simplified Inventory (Presence-Based):
   - Track pantry status: `in_stock`, `running_low`, `out_of_stock` with aisle category and default store routing per ingredient.
   - Track discrete freezer stock: meal name, portion count, date frozen.

3. Household & Audience-Aware Meal Planning:
   - Manage family members (`adult`, `child`, `baby`) and daily meal counts.
   - Track ad-hoc daily visitors (`adult`, `child`, `baby`) per date.
   - Assign audience-specific meals (`all`, `adult`, `child`, `baby`) per date and slot (`breakfast`, `lunch`, `snack`, `dinner`).

4. Multi-Store Shopping Lists:
   - Manage distinct stores (Supermarket, Drugstore, Asian Market, etc.) with create/edit/default/delete support.
   - Auto-generate deduplicated list from planned (unreviewed) meals for a selectable date range, excluding `in_stock` items and routing ingredients to assigned default stores.
   - Quick-add input bar for custom household items.
   - Store staples drawer (tap to add frequent items, create & delete staples).
   - Category aisle grouping (localized `en` / `pt-BR`) and optional pantry restock when clearing checked items.

5. Real-World Meal Review:
   - Post-meal review workflow (guarded against duplicate re-reviews):
     - "Cooked as planned": Pick depleting ingredients (unchecked by default) -> set to `out_of_stock` -> queue on grocery list.
     - "Ate Frozen": Decrement selected frozen item count.
     - "Takeout / Leftovers / Skipped": Log outcome without altering pantry stock.
     - "Cook Extra": Increment frozen meal count automatically.

6. PWA & Offline Support:
   - Installable manifest + icons + Workbox service worker (`NetworkFirst` caching for shopping APIs).
   - Offline shopping list snapshot & mutation queue in IndexedDB with automatic sync on reconnect.

---

## Database Schema Reference (SQLite)

Relational structure (see [schema.sql](./schema.sql) for full DDL and indexes):
- `stores` (id, name, icon, is_default)
- `ingredients` (id, name, category, default_store_id)
- `inventory` (id, ingredient_id, status ['in_stock', 'running_low', 'out_of_stock'], updated_at)
- `store_staples` (id, store_id, item_name, category)
- `recipes` (id, title, description, prep_time_min, cook_time_min, instructions, image_path, created_at)
- `tags` (id, name, is_category_tag)
- `recipe_tags` (recipe_id, tag_id)
- `recipe_ingredients` (id, recipe_id, ingredient_id, display_amount)
- `freezer_inventory` (id, name, recipe_id, quantity, date_frozen)
- `meal_plans` (id, plan_date, meal_type, target_audience, recipe_id, freezer_item_id, is_freezer_meal, status)
- `meal_reviews` (id, meal_plan_id, review_date, outcome, notes, extra_portions_frozen)
- `grocery_list` (id, store_id, item_name, category, is_checked, source, recipe_id, created_at)
- `family_members` (id, name, member_type, daily_meals_count, notes)
- `daily_visitors` (id, visit_date, adult_visitors, child_visitors, baby_visitors, notes)

---

## Execution Roadmap & Checklist

### Phase 1: Project Setup & Infrastructure
- [x] Initial project skeleton (Backend, Frontend, Shared Types/Schemas).
- [x] Configure Linter and Formatter (Ruff for Python, ESLint 9 flat config + Prettier for JS/TS/Vue).
- [x] Configure Test Runner (Pytest and Vitest).
- [x] Database setup with Alembic migrations and performance indexes.
- [x] Verification scripts (`scripts/check.sh`, `scripts/check.ps1`) and GitHub Actions CI.

### Phase 2: Core Data Models & API Endpoints
- [x] CRUD API for Stores, Ingredients, Family Members, and Daily Visitors.
- [x] CRUD API for Recipes, Tags, and Ingredients mapping.
- [x] API for Simplified Inventory (`in_stock`, `running_low`, `out_of_stock`) and bulk audit.
- [x] API for Freezer Inventory management.
- [x] Strict Pydantic v2 validation, FK/integrity error handling, eager loading, and integration tests.

### Phase 3: Planner Engine & Multi-Store Grocery Logic
- [x] API for audience-aware Meal Planning (Weekly view, assign recipe or freezer meal).
- [x] Grocery List compilation logic:
  - Aggregate ingredients from planned (unreviewed) recipes with in-memory deduplication.
  - Exclude items marked `in_stock`.
  - Group items by store and localized category.
- [x] API for Quick-Add custom items, Store Staples drawer, and pantry restock on clear-checked.
- [x] Unit & integration tests for grocery list aggregation, deduplication, and pantry restocking.

### Phase 4: Meal Review & Real-World Tracking
- [x] API for Meal Review processing (`cooked`, `freezer`, `takeout`, `leftovers`, `skipped`) with duplicate-review guard.
- [x] Implement inventory state flips and freezer decrement/increment side-effects upon review submission.
- [x] Write end-to-end workflow tests for meal review state transitions.

### Phase 5: Frontend UI & PWA Implementation
- [x] Responsive desktop sidebar + mobile bottom-nav shell with Lucide icons, toasts, and `en`/`pt-BR` i18n.
- [x] Recipe Manager UI (tag filter, custom tag modal, ingredient mapping, safe Markdown cooking view).
- [x] Weekly Planner UI (audience slots, visitor modal, daily headcount, local-date formatting).
- [x] Multi-Store Shopping List UI (store management, date-range generation, staples drawer, restock checkout).
- [x] Daily Meal Review modal UI (unchecked-by-default depleted ingredients, extra frozen portions).
- [x] Workbox PWA service worker, PWA icons, and IndexedDB offline snapshot + mutation sync queue.

### Phase 6: Dockerization & Deployment Verification
- [x] Multi-stage production `Dockerfile` (non-root UID 1000, production-only deps, `exec uvicorn`).
- [x] `docker-compose.yml` configured for NAS volume persistence, `CORS_ORIGINS`, and `/health` healthcheck.
- [x] Document environment variables and reverse proxy integration (Nginx / NPM / Traefik / Authelia / Authentik).
- [x] Verify full test suite passes (`./scripts/check.sh`).

---

## Verification & Test Execution Protocol

Before making ANY git commit, execute the full verification suite:

```bash
# Full check (Linux / macOS)
./scripts/check.sh

# Or run individually:
cd backend && .venv/bin/ruff check . && .venv/bin/pytest
cd frontend && npm run lint && npm run test && npm run build
```
