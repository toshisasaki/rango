"""add performance indexes on frequently queried columns

Revision ID: 9a3c4e1b2d5f
Revises: 721ce7faac8f
Create Date: 2026-11-30 23:50:00.000000

"""
from collections.abc import Sequence

from alembic import op

# revision identifiers, used by Alembic.
revision: str = '9a3c4e1b2d5f'
down_revision: str | Sequence[str] | None = '721ce7faac8f'
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Add indexes for common filter and join columns."""
    op.create_index('ix_inventory_status', 'inventory', ['status'], unique=False)
    op.create_index('ix_recipe_ingredients_recipe_id', 'recipe_ingredients', ['recipe_id'], unique=False)
    op.create_index('ix_recipe_ingredients_ingredient_id', 'recipe_ingredients', ['ingredient_id'], unique=False)
    op.create_index('ix_meal_plans_plan_date', 'meal_plans', ['plan_date'], unique=False)
    op.create_index('ix_grocery_list_store_id', 'grocery_list', ['store_id'], unique=False)
    op.create_index('ix_grocery_list_is_checked', 'grocery_list', ['is_checked'], unique=False)


def downgrade() -> None:
    """Remove performance indexes."""
    op.drop_index('ix_grocery_list_is_checked', table_name='grocery_list')
    op.drop_index('ix_grocery_list_store_id', table_name='grocery_list')
    op.drop_index('ix_meal_plans_plan_date', table_name='meal_plans')
    op.drop_index('ix_recipe_ingredients_ingredient_id', table_name='recipe_ingredients')
    op.drop_index('ix_recipe_ingredients_recipe_id', table_name='recipe_ingredients')
    op.drop_index('ix_inventory_status', table_name='inventory')
