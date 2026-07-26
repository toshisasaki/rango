from datetime import date

from sqlalchemy.orm import Session

from app.models.models import (
    GroceryItem,
    Ingredient,
    Inventory,
    MealPlan,
    Recipe,
    RecipeIngredient,
    Store,
)


def compile_grocery_list(db: Session, start_date: date, end_date: date) -> list[GroceryItem]:
    # Find default store if available
    default_store = db.query(Store).filter(Store.is_default == True).first()  # noqa: E712
    if not default_store:
        default_store = db.query(Store).first()
    if not default_store:
        # Create fallback store
        default_store = Store(name="Supermarket", icon="🛒", is_default=True)
        db.add(default_store)
        db.flush()

    # Get meal plans in date range
    plans = (
        db.query(MealPlan)
        .filter(
            MealPlan.plan_date >= start_date,
            MealPlan.plan_date <= end_date,
            MealPlan.recipe_id.isnot(None),
            MealPlan.is_freezer_meal == False,  # noqa: E712
        )
        .all()
    )

    added_items = []

    for plan in plans:
        recipe = db.query(Recipe).filter(Recipe.id == plan.recipe_id).first()
        if not recipe:
            continue

        recipe_ings = (
            db.query(RecipeIngredient)
            .filter(RecipeIngredient.recipe_id == recipe.id)
            .all()
        )

        for ri in recipe_ings:
            ing = db.query(Ingredient).filter(Ingredient.id == ri.ingredient_id).first()
            if not ing:
                continue

            # Check inventory status
            inv = db.query(Inventory).filter(Inventory.ingredient_id == ing.id).first()
            if inv and inv.status == "in_stock":
                # Exclude in_stock items
                continue

            # Determine store
            target_store_id = ing.default_store_id if ing.default_store_id else default_store.id

            # Check if item already exists on active grocery list
            existing = (
                db.query(GroceryItem)
                .filter(
                    GroceryItem.store_id == target_store_id,
                    GroceryItem.item_name == ing.name,
                    GroceryItem.is_checked == False,  # noqa: E712
                )
                .first()
            )

            if not existing:
                item = GroceryItem(
                    store_id=target_store_id,
                    item_name=ing.name,
                    category=ing.category or "Other",
                    is_checked=False,
                    source="recipe",
                    recipe_id=recipe.id,
                )
                db.add(item)
                added_items.append(item)

    db.commit()
    return added_items
