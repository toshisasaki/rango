import datetime

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.models import (
    FreezerInventory,
    GroceryItem,
    Ingredient,
    Inventory,
    MealPlan,
    MealReview,
    Store,
)
from app.schemas.schemas import MealReviewCreate


def process_meal_review(db: Session, review_in: MealReviewCreate) -> MealReview:
    meal_plan = db.query(MealPlan).filter(MealPlan.id == review_in.meal_plan_id).first()
    if not meal_plan:
        raise HTTPException(status_code=404, detail="Meal plan not found")

    # Find fallback default store
    default_store = db.query(Store).filter(Store.is_default == True).first()  # noqa: E712
    if not default_store:
        default_store = db.query(Store).first()
    if not default_store:
        default_store = Store(name="Supermarket", icon="🛒", is_default=True)
        db.add(default_store)
        db.flush()

    # 1. Handle Cooked outcome
    if review_in.outcome == "cooked":
        for ing_id in review_in.depleting_ingredient_ids:
            ing = db.query(Ingredient).filter(Ingredient.id == ing_id).first()
            if not ing:
                continue

            inv = db.query(Inventory).filter(Inventory.ingredient_id == ing_id).first()
            if inv:
                inv.status = "out_of_stock"
            else:
                inv = Inventory(ingredient_id=ing_id, status="out_of_stock")
                db.add(inv)

            target_store_id = ing.default_store_id if ing.default_store_id else default_store.id

            existing_grocery = (
                db.query(GroceryItem)
                .filter(
                    GroceryItem.store_id == target_store_id,
                    GroceryItem.item_name == ing.name,
                    GroceryItem.is_checked == False,  # noqa: E712
                )
                .first()
            )

            if not existing_grocery:
                grocery_item = GroceryItem(
                    store_id=target_store_id,
                    item_name=ing.name,
                    category=ing.category or "Other",
                    is_checked=False,
                    source="recipe",
                    recipe_id=meal_plan.recipe_id,
                )
                db.add(grocery_item)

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
