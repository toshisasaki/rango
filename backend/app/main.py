from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.exc import IntegrityError

from app.config import settings
from app.routers import (
    data_transfer,
    family_members,
    freezer,
    grocery,
    ingredients,
    inventory,
    meal_plans,
    meal_reviews,
    recipes,
    staples,
    stores,
    tags,
    visitors,
)

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(IntegrityError)
async def integrity_error_handler(_request: Request, _exc: IntegrityError):
    return JSONResponse(
        status_code=409,
        content={"detail": "Database integrity constraint violated (duplicate or invalid reference)."},
    )


app.include_router(stores.router, prefix=settings.API_V1_STR)
app.include_router(ingredients.router, prefix=settings.API_V1_STR)
app.include_router(tags.router, prefix=settings.API_V1_STR)
app.include_router(recipes.router, prefix=settings.API_V1_STR)
app.include_router(inventory.router, prefix=settings.API_V1_STR)
app.include_router(freezer.router, prefix=settings.API_V1_STR)
app.include_router(meal_plans.router, prefix=settings.API_V1_STR)
app.include_router(staples.router, prefix=settings.API_V1_STR)
app.include_router(grocery.router, prefix=settings.API_V1_STR)
app.include_router(meal_reviews.router, prefix=settings.API_V1_STR)
app.include_router(family_members.router, prefix=settings.API_V1_STR)
app.include_router(visitors.router, prefix=settings.API_V1_STR)
app.include_router(data_transfer.router, prefix=settings.API_V1_STR)


@app.get("/health")
def health_check():
    return {"status": "ok", "project": settings.PROJECT_NAME, "version": settings.VERSION}


def resolve_spa_file(static_root: Path, full_path: str) -> Path:
    """Safely resolve a requested static file inside static_root, falling back to index.html."""
    cleaned = full_path.lstrip("/")
    if cleaned:
        candidate = (static_root / cleaned).resolve()
        if candidate.is_relative_to(static_root) and candidate.is_file():
            return candidate
    return static_root / "index.html"


# Serve SPA static assets in production
_base_dir = Path(__file__).resolve().parent
static_dir = (_base_dir / ".." / "static").resolve()
if not static_dir.exists():
    static_dir = (_base_dir / ".." / ".." / "frontend" / "dist").resolve()

if static_dir.exists():
    assets_dir = static_dir / "assets"
    if assets_dir.is_dir():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")

    @app.get("/{full_path:path}")
    def serve_spa(full_path: str):
        api_prefix = settings.API_V1_STR.lstrip("/")
        if full_path == api_prefix or full_path.startswith(f"{api_prefix}/"):
            raise HTTPException(status_code=404, detail="Not found")
        target = resolve_spa_file(static_dir, full_path)
        if not target.is_file():
            raise HTTPException(status_code=404, detail="Not found")
        return FileResponse(target)
