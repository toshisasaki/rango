import datetime

from fastapi import HTTPException
from sqlalchemy.orm import Session, joinedload

from app.models.models import (
    FreezerInventory,
    GroceryItem,
    Ingredient,
    Inventory,
    MealPlan,
    MealReview,
)
from app.schemas.schemas import MealReviewCreate
from app.services.store_service import get_or_create_default_store


def process_meal_review(db: Session, review_in: MealReviewCreate) -> MealReview:
    meal_plan = (
        db.query(MealPlan)
        .options(joinedload(MealPlan.recipe), joinedload(MealPlan.freezer_item))
        .filter(MealPlan.id == review_in.meal_plan_id)
        .first()
    )
    if not meal_plan:
        raise HTTPException(status_code=404, detail="Meal plan not found")

    if meal_plan.status == "reviewed":
        raise HTTPException(status_code=409, detail="Meal plan has already been reviewed")

    # 1. Handle Cooked outcome
    if review_in.outcome == "cooked" and review_in.depleting_ingredient_ids:
        default_store = get_or_create_default_store(db)
        unique_ing_ids = list(dict.fromkeys(review_in.depleting_ingredient_ids))

        ingredients = (
            db.query(Ingredient)
            .options(joinedload(Ingredient.inventory))
            .filter(Ingredient.id.in_(unique_ing_ids))
            .all()
        )

        existing_keys: set[tuple[int, str]] = {
            (row.store_id, row.item_name.strip().lower())
            for row in db.query(GroceryItem.store_id, GroceryItem.item_name)
            .filter(GroceryItem.is_checked.is_(False))
            .all()
        }

        for ing in ingredients:
            if ing.inventory:
                ing.inventory.status = "out_of_stock"
            else:
                db.add(Inventory(ingredient_id=ing.id, status="out_of_stock"))

            target_store_id = ing.default_store_id if ing.default_store_id else default_store.id
            dedup_key = (target_store_id, ing.name.strip().lower())

            if dedup_key not in existing_keys:
                grocery_item = GroceryItem(
                    store_id=target_store_id,
                    item_name=ing.name,
                    category=ing.category or "Other",
                    is_checked=False,
                    source="recipe",
                    recipe_id=meal_plan.recipe_id,
                )
                db.add(grocery_item)
                existing_keys.add(dedup_key)

    # 2. Handle Freezer meal outcome (decrement count)
    elif review_in.outcome == "freezer":
        if meal_plan.freezer_item_id:
            freezer_item = (
                db.query(FreezerInventory)
                .filter(FreezerInventory.id == meal_plan.freezer_item_id)
                .first()
            )
            if freezer_item:
                freezer_item.quantity -= 1
                if freezer_item.quantity <= 0:
                    db.delete(freezer_item)

    # 3. Handle Extra portions frozen
    if review_in.extra_portions_frozen > 0:
        item_name = "Extra Meal"
        recipe_id = meal_plan.recipe_id
        if meal_plan.recipe:
            item_name = f"{meal_plan.recipe.title} (Frozen)"

        existing_freezer = None
        if recipe_id:
            existing_freezer = (
                db.query(FreezerInventory)
                .filter(FreezerInventory.recipe_id == recipe_id)
                .first()
            )

        if existing_freezer:
            existing_freezer.quantity += review_in.extra_portions_frozen
            existing_freezer.date_frozen = datetime.date.today()
        else:
            new_freezer = FreezerInventory(
                name=item_name,
                recipe_id=recipe_id,
                quantity=review_in.extra_portions_frozen,
                date_frozen=datetime.date.today(),
            )
            db.add(new_freezer)

    # 4. Mark meal plan as reviewed
    meal_plan.status = "reviewed"

    # 5. Save audit review log
    review = MealReview(
        meal_plan_id=review_in.meal_plan_id,
        outcome=review_in.outcome,
        notes=review_in.notes,
        extra_portions_frozen=review_in.extra_portions_frozen,
    )
    db.add(review)
    db.commit()
    db.refresh(review)
    return review
