from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models.models import GroceryItem, Ingredient, Inventory, Recipe, Store
from app.schemas.schemas import (
    GenerateGroceryRequest,
    GroceryItemCreate,
    GroceryItemOut,
    GroceryItemUpdate,
)
from app.services.grocery_service import compile_grocery_list

router = APIRouter(prefix="/grocery", tags=["grocery"])


@router.get("", response_model=list[GroceryItemOut])
def get_grocery_items(
    store_id: int | None = None,
    is_checked: bool | None = None,
    db: Session = Depends(get_db),
):
    query = db.query(GroceryItem).options(joinedload(GroceryItem.store))
    if store_id:
        query = query.filter(GroceryItem.store_id == store_id)
    if is_checked is not None:
        query = query.filter(GroceryItem.is_checked == is_checked)
    return query.order_by(GroceryItem.category.asc(), GroceryItem.item_name.asc()).all()


@router.post("", response_model=GroceryItemOut, status_code=status.HTTP_201_CREATED)
def add_grocery_item(item_in: GroceryItemCreate, db: Session = Depends(get_db)):
    if not db.query(Store.id).filter(Store.id == item_in.store_id).first():
        raise HTTPException(status_code=404, detail="Store not found")
    if item_in.recipe_id is not None and not db.query(Recipe.id).filter(Recipe.id == item_in.recipe_id).first():
        raise HTTPException(status_code=404, detail="Recipe not found")

    item = GroceryItem(**item_in.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.patch("/{item_id}", response_model=GroceryItemOut)
def update_grocery_item(
    item_id: int, item_in: GroceryItemUpdate, db: Session = Depends(get_db)
):
    item = (
        db.query(GroceryItem)
        .options(joinedload(GroceryItem.store))
        .filter(GroceryItem.id == item_id)
        .first()
    )
    if not item:
        raise HTTPException(status_code=404, detail="Grocery item not found")

    data = item_in.model_dump(exclude_unset=True)
    if "store_id" in data and data["store_id"] is not None:
        if not db.query(Store.id).filter(Store.id == data["store_id"]).first():
            raise HTTPException(status_code=404, detail="Store not found")

    for key, value in data.items():
        setattr(item, key, value)

    db.commit()
    db.refresh(item)
    return item


@router.delete("/clear-checked", status_code=status.HTTP_204_NO_CONTENT)
def clear_checked_items(
    restock_pantry: bool = False,
    db: Session = Depends(get_db),
):
    if restock_pantry:
        checked_items = db.query(GroceryItem).filter(GroceryItem.is_checked.is_(True)).all()
        checked_names = {item.item_name.strip().lower() for item in checked_items if item.item_name}
        if checked_names:
            matching_ingredients = (
                db.query(Ingredient)
                .options(joinedload(Ingredient.inventory))
                .filter(func.lower(Ingredient.name).in_(checked_names))
                .all()
            )
            for ing in matching_ingredients:
                if ing.inventory:
                    ing.inventory.status = "in_stock"
                else:
                    db.add(Inventory(ingredient_id=ing.id, status="in_stock"))

    db.query(GroceryItem).filter(GroceryItem.is_checked.is_(True)).delete()
    db.commit()
    return None


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_grocery_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(GroceryItem).filter(GroceryItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Grocery item not found")
    db.delete(item)
    db.commit()
    return None


@router.post("/generate", response_model=list[GroceryItemOut])
def generate_grocery_list(req: GenerateGroceryRequest, db: Session = Depends(get_db)):
    items = compile_grocery_list(db, req.start_date, req.end_date)
    return items
