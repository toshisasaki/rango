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
- Backend: Python (FastAPI) or Node.js (TypeScript / Fastify / Express)
- Database: SQLite3 with WAL mode enabled (use ORM like SQLAlchemy/Alembic or Prisma)
- Frontend: Modern SPA/PWA (React or Vue with Tailwind CSS, Vite, and Workbox)
- Containerization: Dockerfile + docker-compose.yml

---

## Mandatory Feature Blueprint

1. Recipe Management:
   - CRUD recipes with title, description, instructions (Markdown), prep/cook times.
   - Dynamic tag assignment: Audience tags (`Adult`, `Baby`, `Child`) and custom search tags (`Vegetarian`, `Quick`, etc.).
   - Ingredients mapping with display text amounts.

2. Simplified Inventory (Presence-Based):
   - Track pantry status: `in_stock`, `running_low`, `out_of_stock`. No exact weights or counts required for pantry items.
   - Track discrete freezer stock: meal name, portion count, date frozen.

3. Multi-Store Shopping Lists:
   - Manage distinct stores (Supermarket, Drugstore, Asian Market, etc.).
   - Auto-generate list from planned weekly recipes, routing ingredients to assigned default stores.
   - Quick-add input bar for custom household items.
   - Store staples drawer (tap to add frequent items).
   - Category aisle grouping (Produce, Dairy, Household).

4. Real-World Meal Review:
   - Post-meal review workflow:
     - "Cooked as planned": Pick depleting ingredients -> set to `out_of_stock` -> queue on grocery list.
     - "Ate Frozen": Decrement selected frozen item count.
     - "Takeout / Leftovers / Skipped": Log outcome without altering pantry stock.
     - "Cook Extra": Increment frozen meal count automatically.

5. PWA & Offline Support:
   - Manifest + Service worker caching for shopping view.
   - Offline shopping list checking with background sync when reconnected.

---

## Database Schema Reference (SQLite)

Implement the following relational structure:
- `stores` (id, name, icon, is_default)
- `ingredients` (id, name, category, default_store_id)
- `inventory` (id, ingredient_id, status ['in_stock', 'running_low', 'out_of_stock'])
- `store_staples` (id, store_id, item_name, category)
- `recipes` (id, title, description, prep_time_min, cook_time_min, instructions)
- `tags` (id, name, is_category_tag)
- `recipe_tags` (recipe_id, tag_id)
- `recipe_ingredients` (id, recipe_id, ingredient_id, display_amount)
- `freezer_inventory` (id, name, recipe_id, quantity, date_frozen)
- `meal_plans` (id, plan_date, meal_type, recipe_id, freezer_item_id, is_freezer_meal, status)
- `meal_reviews` (id, meal_plan_id, review_date, outcome, notes, extra_portions_frozen)
- `grocery_list` (id, store_id, item_name, category, is_checked, source, recipe_id)

---

## Execution Roadmap & Checklist

### Phase 1: Project Setup & Infrastructure
- [ ] Initial project skeleton (Backend, Frontend, Shared Types/Schemas).
- [ ] Configure Linter and Formatter (e.g., Ruff/Black for Python, ESLint/Prettier for JS/TS).
- [ ] Configure Test Runner (Pytest or Vitest/Jest).
- [ ] Database setup with initial migration script.
- [ ] Pre-commit hook or script verifying `lint` + `test` execution.
- [ ] **COMMIT:** "chore: initialize project architecture, DB migrations, and test runner"

### Phase 2: Core Data Models & API Endpoints
- [ ] CRUD API for Stores & Ingredients.
- [ ] CRUD API for Recipes, Tags, and Ingredients mapping.
- [ ] API for Simplified Inventory (`in_stock`, `running_low`, `out_of_stock`).
- [ ] API for Freezer Inventory management.
- [ ] Write integration tests for all CRUD endpoints.
- [ ] **COMMIT:** "feat(api): implement recipe, inventory, and store endpoints with tests"

### Phase 3: Planner Engine & Multi-Store Grocery Logic
- [ ] API for Meal Planning (Weekly view, assign recipe or freezer meal).
- [ ] Grocery List compilation logic:
  - Aggregate ingredients from scheduled recipes.
  - Exclude items marked `in_stock`.
  - Group items by store and category.
- [ ] API for Quick-Add custom items and Store Staples drawer.
- [ ] Write unit tests for grocery list aggregation and pantry deduction logic.
- [ ] **COMMIT:** "feat(planner): implement meal plan scheduling and grocery list aggregation"

### Phase 4: Meal Review & Real-World Tracking
- [ ] API for Meal Review processing (`cooked`, `freezer`, `takeout`, `leftovers`).
- [ ] Implement inventory state flips and freezer decrement side-effects upon review submission.
- [ ] Write end-to-end workflow tests for meal review state transitions.
- [ ] **COMMIT:** "feat(review): implement post-meal audit flow and inventory side-effects"

### Phase 5: Frontend UI & PWA Implementation
- [ ] Setup UI shell with mobile/desktop responsive navigation.
- [ ] Implement Recipe Manager UI (filter by Adult/Baby tags).
- [ ] Implement Desktop Drag-and-Drop / Mobile Card Weekly Planner UI.
- [ ] Implement Multi-Store Shopping List UI with Category Grouping and Staples Drawer.
- [ ] Implement Daily Meal Review modal UI.
- [ ] Setup Workbox PWA service worker and IndexedDB sync for offline shopping capability.
- [ ] **COMMIT:** "feat(ui): complete frontend single page app with offline PWA support"

### Phase 6: Dockerization & Deployment Verification
- [ ] Create optimized production `Dockerfile`.
- [ ] Create `docker-compose.yml` configured for NAS volume persistence and healthchecks.
- [ ] Document environment variables and reverse proxy integration (Traefik/Authelia).
- [ ] Verify full test suite passes.
- [ ] **COMMIT:** "ci(deploy): add docker containerization and deployment instructions"

---

## Verification & Test Execution Protocol

Before making ANY git commit, execute the following commands (or equivalent script):

```bash
# Backend verification
cd backend && linter_command && test_command

# Frontend verification
cd frontend && linter_command && test_command