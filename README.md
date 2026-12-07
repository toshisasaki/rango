# 🦎 Rango — Self-Hosted Meal & Grocery Planner

Rango is a self-hosted, offline-first Web Application & PWA designed for containerized home NAS deployment (Synology, Unraid, TrueNAS, Docker).

## 🚀 Features

- **Recipe Management & Cooking View**: CRUD recipes with prep/cook times, custom search & audience tags, ingredient mappings, and a read-only cooking view with safe Markdown instruction rendering.
- **Audience-Aware Weekly Meal Planner**: 7-day grid supporting `breakfast`, `lunch`, `snack`, and `dinner` slots with per-audience meal assignments (`All Family`, `Adults`, `Children`, `Baby`), freezer meal scheduling, and daily household + visitor headcount badges.
- **Family & Ad-Hoc Visitors**: Configure household members (`adult`, `child`, `baby`) with daily meal counts, and track extra guests per day.
- **Simplified Pantry Inventory**: Presence-based status tracking (`in_stock`, `running_low`, `out_of_stock`) with aisle categories and **default store assignment** per ingredient for multi-store routing.
- **Discrete Freezer Tracking**: Portion counts and date frozen for pre-cooked meals and batch leftovers.
- **Multi-Store Shopping List**:
  - Generate items from planned (unreviewed) meals for any custom date range, automatically excluding `in_stock` pantry items and deduplicating shared ingredients.
  - Manage stores (create, edit, set default, delete) and store-specific quick-add staples.
  - Clear checked items with an option to **restock matching pantry ingredients** back to `in_stock`.
- **Real-World Meal Review Workflow**: Post-meal audit flow to mark depleted ingredients as `out_of_stock` and queue them onto the shopping list, decrement freezer portions, log takeout/leftovers/skipped meals, or add extra frozen portions.
- **Offline-First PWA**: Workbox service worker (`NetworkFirst` caching for shopping APIs), installable PWA manifest & icons, and IndexedDB snapshot + mutation queue that automatically syncs offline grocery changes upon reconnection.
- **Bulk Import/Export & Quick-Paste Seeding**: Name-based JSON import/export with dry-run preview, starter template & AI prompt helper, quick-paste multi-line bulk add for Pantry and Freezer, and a zero-dependency CLI helper (`scripts/rango_data.py`).
- **Bilingual UI (i18n)**: Full English (`en`) and Brazilian Portuguese (`pt-BR`) localization.

---

## 📚 Documentation

- [System Architecture & Stack](./docs/architecture.txt)
- [SQLite Database Schema](./docs/schema.sql)
- [Nginx Reverse Proxy & ForwardAuth Guide](./docs/nginx-reverse-proxy.md)
- [Project Roadmap & Spec](./docs/rango-prompt.md)
- [Development & Commit Guidelines](./AGENTS.md)

---

## 🛠️ Local Development & Running Tests

### Prerequisites
- Python 3.10+
- Node.js 20+

### Verification Script
Run the full linter, test suite, and production build before committing:

```bash
# Linux / macOS
./scripts/check.sh
```

```powershell
# Windows
powershell -ExecutionPolicy Bypass -File .\scripts\check.ps1
```

### Manual Execution

```bash
# Backend
cd backend
python -m venv .venv
source .venv/bin/activate # or .venv\Scripts\Activate.ps1 on Windows
pip install -r requirements-dev.txt
alembic upgrade head
uvicorn app.main:app --reload

# Frontend
cd frontend
npm install
npm run dev
```

Once running locally:
- Frontend dev server: `http://localhost:5173` (proxies `/api` to `:8000`)
- Backend API & interactive Swagger docs: `http://localhost:8000/docs`
- OpenAPI schema: `http://localhost:8000/api/openapi.json`
- Health check: `http://localhost:8000/health`

### Bulk Import / Export & Seeding

You can populate Rango in seconds using either the built-in **Import / Export** button in the sidebar (supports `.json` upload, direct paste, dry-run preview, starter template download, and an AI prompt helper), the **Bulk Add** quick-paste buttons in Pantry and Freezer, or the CLI helper script:

```bash
# Preview importing the sample seed file without modifying the database
python3 scripts/rango_data.py import docs/sample-import.json --dry-run

# Import into a local or NAS instance (skips existing items by default; pass --update to overwrite)
python3 scripts/rango_data.py import docs/sample-import.json --url http://localhost:8000

# Export a full JSON backup
python3 scripts/rango_data.py export backup.json --url http://localhost:8000
```

---

## ⚙️ Environment Variables

| Variable | Default | Description |
| :--- | :--- | :--- |
| `DATABASE_URL` | `sqlite:///./rango.db` | SQLAlchemy database URL (`sqlite:////data/rango.db` in Docker). |
| `PROJECT_NAME` | `Rango Meal & Grocery Planner` | Application title shown in OpenAPI and `/health`. |
| `VERSION` | `0.1.0` | API version metadata. |
| `API_V1_STR` | `/api` | Base prefix for all REST endpoints. |
| `CORS_ORIGINS` | `http://localhost:5173,http://127.0.0.1:5173` | Comma-separated list (or JSON array) of allowed CORS origins. |

---

## 🐳 Containerized NAS Deployment (Docker Compose)

The production image runs as a non-root user (`rango`, UID `1000`), automatically executes `alembic upgrade head` on startup, and runs `uvicorn` as PID 1 for clean SQLite WAL shutdowns.

### Quick Start

1. Ensure your host `./data` directory is writable by UID `1000` (e.g., `mkdir -p data && chown 1000:1000 data`).

2. Create a `docker-compose.yml` on your NAS:

```yaml
services:
  rango:
    image: rango:latest
    build: .
    container_name: rango
    restart: unless-stopped
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=sqlite:////data/rango.db
      # Optional: comma-separated list of allowed CORS origins
      # - CORS_ORIGINS=https://rango.local.home
    volumes:
      - ./data:/data
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 5s
      retries: 3
      start_period: 5s
```

3. Start the container:

```bash
docker compose up -d
```

4. Access Rango at `http://<your-nas-ip>:8000`.

### Reverse Proxy & ForwardAuth (Nginx / Nginx Proxy Manager / Traefik / Authelia)

Rango is designed to run behind a reverse proxy handling TLS termination and ForwardAuth.

For comprehensive Nginx configuration (including Nginx Proxy Manager, Authelia/Authentik ForwardAuth, and PWA Cache-Control headers), see the [Nginx Reverse Proxy Guide](./docs/nginx-reverse-proxy.md).

#### Nginx Server Block Example

```nginx
server {
    listen 443 ssl http2;
    server_name rango.local.home;

    ssl_certificate /etc/letsencrypt/live/rango.local.home/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/rango.local.home/privkey.pem;

    client_max_body_size 20M;

    location / {
        proxy_pass http://rango:8000;
        proxy_http_version 1.1;
        proxy_set_header Host $http_host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_set_header X-Forwarded-Host $host;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }

    # Disable caching for PWA service worker and manifest files
    location ~* /(sw\.js|registerSW\.js|manifest\.webmanifest)$ {
        proxy_pass http://rango:8000;
        proxy_set_header Host $http_host;
        proxy_set_header X-Forwarded-Proto $scheme;
        add_header Cache-Control "no-cache, no-store, must-revalidate";
    }
}
```

#### Traefik Docker Labels Example

```yaml
labels:
  - "traefik.enable=true"
  - "traefik.http.routers.rango.rule=Host(`rango.local.home`)"
  - "traefik.http.routers.rango.entrypoints=websecure"
  - "traefik.http.routers.rango.tls=true"
  - "traefik.http.routers.rango.middlewares=authelia@docker"
  - "traefik.http.services.rango.loadbalancer.server.port=8000"
```
