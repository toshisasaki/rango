# 🦎 Rango — Self-Hosted Meal & Grocery Planner

Rango is a self-hosted, offline-first Web Application & PWA designed for containerized home NAS deployment (Synology, Unraid, TrueNAS, Docker).

## 🚀 Features

- **Recipe Management**: CRUD recipes with audience tags (`Adult`, `Baby`, `Child`), search tags, and ingredients mapping.
- **Simplified Pantry Inventory**: Status-based tracking (`in_stock`, `running_low`, `out_of_stock`).
- **Discrete Freezer Tracking**: Portion counts and date frozen for pre-cooked meals.
- **Weekly Meal Planner**: Desktop 7-day grid and mobile card view (`lunch`, `dinner`, `snack`).
- **Multi-Store Shopping List**: Auto-generate lists from planned recipes, excluding in-stock pantry items, grouped by store and aisle category.
- **Store Staples Drawer**: Quick-add frequent purchases with one tap.
- **Real-World Meal Review Workflow**: Post-meal audit flow to flip ingredient statuses, queue out-of-stock items, decrement freezer items, or increment extra frozen portions.
- **PWA & Offline Support**: Workbox service worker caching and IndexedDB offline persistence.

---

## 🛠️ Local Development & Running Tests

### Prerequisites
- Python 3.10+
- Node.js 20+

### Verification Script
Run the automated test runner and linter before committing:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\check.ps1
```

### Manual Execution

```bash
# Backend
cd backend
python -m venv .venv
source .venv/bin/activate # or .venv\Scripts\Activate.ps1 on Windows
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload

# Frontend
cd frontend
npm install
npm run dev
```

---

## 🐳 Containerized NAS Deployment (Docker Compose)

### Quick Start

1. Create a `docker-compose.yml` on your NAS:

```yaml
version: '3.8'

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
    volumes:
      - ./data:/data
```

2. Start the container:

```bash
docker-compose up -d
```

3. Access Rango at `http://<your-nas-ip>:8000`.

### Reverse Proxy & ForwardAuth (Traefik / Authentik / Authelia)

Rango is designed to run behind a reverse proxy handling TLS termination and ForwardAuth.

Example Traefik Docker labels:

```yaml
labels:
  - "traefik.enable=true"
  - "traefik.http.routers.rango.rule=Host(`rango.local.home`)"
  - "traefik.http.routers.rango.entrypoints=websecure"
  - "traefik.http.routers.rango.tls=true"
  - "traefik.http.routers.rango.middlewares=authelia@docker"
  - "traefik.http.services.rango.loadbalancer.server.port=8000"
```
