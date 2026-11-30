from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models.models import Ingredient, Inventory, Store
from app.schemas.schemas import IngredientCreate, IngredientOut, IngredientUpdate

router = APIRouter(prefix="/ingredients", tags=["ingredients"])


@router.get("", response_model=list[IngredientOut])
def get_ingredients(
    category: str | None = None,
    store_id: int | None = None,
    db: Session = Depends(get_db),
):
    query = db.query(Ingredient).options(joinedload(Ingredient.default_store))
    if category:
        query = query.filter(Ingredient.category == category)
    if store_id:
        query = query.filter(Ingredient.default_store_id == store_id)
    return query.order_by(Ingredient.name.asc()).all()


@router.post("", response_model=IngredientOut, status_code=status.HTTP_201_CREATED)
def create_ingredient(ingredient_in: IngredientCreate, db: Session = Depends(get_db)):
    existing = db.query(Ingredient).filter(Ingredient.name == ingredient_in.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="Ingredient with this name already exists")

    if ingredient_in.default_store_id is not None:
        if not db.query(Store.id).filter(Store.id == ingredient_in.default_store_id).first():
            raise HTTPException(status_code=404, detail="Default store not found")

    ingredient = Ingredient(**ingredient_in.model_dump())
    db.add(ingredient)
    db.flush()

    # Automatically create inventory entry
    inventory = Inventory(ingredient_id=ingredient.id, status="in_stock")
    db.add(inventory)

    db.commit()
    db.refresh(ingredient)
    return ingredient


@router.get("/{ingredient_id}", response_model=IngredientOut)
def get_ingredient(ingredient_id: int, db: Session = Depends(get_db)):
    ingredient = (
        db.query(Ingredient)
        .options(joinedload(Ingredient.default_store))
        .filter(Ingredient.id == ingredient_id)
        .first()
    )
    if not ingredient:
        raise HTTPException(status_code=404, detail="Ingredient not found")
    return ingredient


@router.put("/{ingredient_id}", response_model=IngredientOut)
def update_ingredient(
    ingredient_id: int, ingredient_in: IngredientUpdate, db: Session = Depends(get_db)
):
    ingredient = (
        db.query(Ingredient)
        .options(joinedload(Ingredient.default_store))
        .filter(Ingredient.id == ingredient_id)
        .first()
    )
    if not ingredient:
        raise HTTPException(status_code=404, detail="Ingredient not found")

    data = ingredient_in.model_dump(exclude_unset=True)
    if "name" in data and data["name"] != ingredient.name:
        dup = (
            db.query(Ingredient)
            .filter(Ingredient.name == data["name"], Ingredient.id != ingredient_id)
            .first()
        )
        if dup:
            raise HTTPException(status_code=400, detail="Ingredient with this name already exists")

    if "default_store_id" in data and data["default_store_id"] is not None:
        if not db.query(Store.id).filter(Store.id == data["default_store_id"]).first():
            raise HTTPException(status_code=404, detail="Default store not found")

    for key, value in data.items():
        setattr(ingredient, key, value)

    db.commit()
    db.refresh(ingredient)
    return ingredient


@router.delete("/{ingredient_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_ingredient(ingredient_id: int, db: Session = Depends(get_db)):
    ingredient = db.query(Ingredient).filter(Ingredient.id == ingredient_id).first()
    if not ingredient:
        raise HTTPException(status_code=404, detail="Ingredient not found")
    db.delete(ingredient)
    db.commit()
    return None
