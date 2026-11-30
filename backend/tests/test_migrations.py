from pathlib import Path

from alembic.config import Config
from sqlalchemy import create_engine, inspect

from alembic import command


def test_alembic_upgrade_and_downgrade(tmp_path: Path):
    db_file = tmp_path / "migration_test.db"
    backend_dir = Path(__file__).resolve().parent.parent
    alembic_cfg = Config(str(backend_dir / "alembic.ini"))
    alembic_cfg.set_main_option("script_location", str(backend_dir / "alembic"))

    # Override DATABASE_URL via env-backed settings attribute for alembic/env.py
    from app.config import settings

    original_url = settings.DATABASE_URL
    settings.DATABASE_URL = f"sqlite:///{db_file}"
    try:
        command.upgrade(alembic_cfg, "head")

        engine = create_engine(f"sqlite:///{db_file}")
        inspector = inspect(engine)
        tables = set(inspector.get_table_names())
        assert "meal_plans" in tables
        assert "daily_visitors" in tables
        assert "family_members" in tables

        meal_plan_cols = {c["name"] for c in inspector.get_columns("meal_plans")}
        assert "target_audience" in meal_plan_cols
        engine.dispose()

        command.downgrade(alembic_cfg, "base")
        command.upgrade(alembic_cfg, "head")
    finally:
        settings.DATABASE_URL = original_url
