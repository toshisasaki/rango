from datetime import date

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.models import MealPlan
from app.schemas.schemas import MealPlanCreate, MealPlanOut

router = APIRouter(prefix="/meal-plans", tags=["meal-plans"])


@router.get("", response_model=list[MealPlanOut])
def get_meal_plans(
    start_date: date | None = None,
    end_date: date | None = None,
    db: Session = Depends(get_db),
):
    query = db.query(MealPlan)
    if start_date:
        query = query.filter(MealPlan.plan_date >= start_date)
    if end_date:
        query = query.filter(MealPlan.plan_date <= end_date)
    return query.order_by(MealPlan.plan_date.asc(), MealPlan.meal_type.asc()).all()


@router.post("", response_model=MealPlanOut, status_code=status.HTTP_201_CREATED)
def create_or_update_meal_plan(plan_in: MealPlanCreate, db: Session = Depends(get_db)):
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
        db.refresh(existing)
        return existing
    else:
        new_plan = MealPlan(**plan_in.model_dump())
        db.add(new_plan)
        db.commit()
        db.refresh(new_plan)
        return new_plan


@router.delete("/{plan_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_meal_plan(plan_id: int, db: Session = Depends(get_db)):
    plan = db.query(MealPlan).filter(MealPlan.id == plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Meal plan slot not found")
    db.delete(plan)
    db.commit()
    return None
