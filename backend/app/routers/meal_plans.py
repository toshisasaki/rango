from datetime import date

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models.models import FreezerInventory, Ingredient, MealPlan, Recipe, RecipeIngredient
from app.schemas.schemas import MealPlanCreate, MealPlanOut

router = APIRouter(prefix="/meal-plans", tags=["meal-plans"])


def _meal_plan_options():
    return (
        joinedload(MealPlan.freezer_item),
        joinedload(MealPlan.recipe).selectinload(Recipe.tags),
        joinedload(MealPlan.recipe)
        .selectinload(Recipe.recipe_ingredients)
        .joinedload(RecipeIngredient.ingredient)
        .joinedload(Ingredient.default_store),
    )


@router.get("", response_model=list[MealPlanOut])
def get_meal_plans(
    start_date: date | None = None,
    end_date: date | None = None,
    db: Session = Depends(get_db),
):
    query = db.query(MealPlan).options(*_meal_plan_options())
    if start_date:
        query = query.filter(MealPlan.plan_date >= start_date)
    if end_date:
        query = query.filter(MealPlan.plan_date <= end_date)
    return query.order_by(MealPlan.plan_date.asc(), MealPlan.meal_type.asc()).all()


@router.post("", response_model=MealPlanOut, status_code=status.HTTP_201_CREATED)
def create_or_update_meal_plan(plan_in: MealPlanCreate, db: Session = Depends(get_db)):
    if plan_in.recipe_id is not None:
        if not db.query(Recipe.id).filter(Recipe.id == plan_in.recipe_id).first():
            raise HTTPException(status_code=404, detail="Recipe not found")
    if plan_in.freezer_item_id is not None:
        if (
            not db.query(FreezerInventory.id)
            .filter(FreezerInventory.id == plan_in.freezer_item_id)
            .first()
        ):
            raise HTTPException(status_code=404, detail="Freezer item not found")

    existing = (
        db.query(MealPlan)
        .filter(
            MealPlan.plan_date == plan_in.plan_date,
            MealPlan.meal_type == plan_in.meal_type,
            MealPlan.target_audience == plan_in.target_audience,
        )
        .first()
    )

    if existing:
        existing.recipe_id = plan_in.recipe_id
        existing.freezer_item_id = plan_in.freezer_item_id
        existing.is_freezer_meal = plan_in.is_freezer_meal
        existing.status = "planned"
        db.commit()
        target_id = existing.id
    else:
        new_plan = MealPlan(**plan_in.model_dump())
        db.add(new_plan)
        db.commit()
        target_id = new_plan.id

    return db.query(MealPlan).options(*_meal_plan_options()).filter(MealPlan.id == target_id).first()


@router.delete("/{plan_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_meal_plan(plan_id: int, db: Session = Depends(get_db)):
    plan = db.query(MealPlan).filter(MealPlan.id == plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Meal plan slot not found")
    db.delete(plan)
    db.commit()
    return None
