from datetime import date

from sqlalchemy.orm import Session, joinedload

from app.models.models import (
    GroceryItem,
    Ingredient,
    MealPlan,
    Recipe,
    RecipeIngredient,
)
from app.services.store_service import get_or_create_default_store


def compile_grocery_list(db: Session, start_date: date, end_date: date) -> list[GroceryItem]:
    default_store = get_or_create_default_store(db)

    # Eager-load planned recipes, recipe ingredients, ingredients, and inventory in one pass
    plans = (
        db.query(MealPlan)
        .options(
            joinedload(MealPlan.recipe)
            .selectinload(Recipe.recipe_ingredients)
            .joinedload(RecipeIngredient.ingredient)
            .joinedload(Ingredient.inventory)
        )
        .filter(
            MealPlan.plan_date >= start_date,
            MealPlan.plan_date <= end_date,
            MealPlan.recipe_id.isnot(None),
            MealPlan.is_freezer_meal.is_(False),
            MealPlan.status == "planned",
        )
        .all()
    )

    # Preload unchecked grocery items into a set to avoid N+1 queries and autoflush=False duplicates
    existing_keys: set[tuple[int, str]] = {
        (row.store_id, row.item_name.strip().lower())
        for row in db.query(GroceryItem.store_id, GroceryItem.item_name)
        .filter(GroceryItem.is_checked.is_(False))
        .all()
    }

    added_items: list[GroceryItem] = []

    for plan in plans:
        recipe = plan.recipe
        if not recipe:
            continue

        for ri in recipe.recipe_ingredients:
            ing = ri.ingredient
            if not ing:
                continue

            # Exclude ingredients currently marked in_stock
            if ing.inventory and ing.inventory.status == "in_stock":
                continue

            target_store_id = ing.default_store_id if ing.default_store_id else default_store.id
            dedup_key = (target_store_id, ing.name.strip().lower())

            if dedup_key not in existing_keys:
                item = GroceryItem(
                    store_id=target_store_id,
                    item_name=ing.name,
                    category=ing.category or "Other",
                    is_checked=False,
                    source="recipe",
                    recipe_id=recipe.id,
                )
                db.add(item)
                existing_keys.add(dedup_key)
                added_items.append(item)

    db.commit()
    for item in added_items:
        db.refresh(item)
    return added_items
