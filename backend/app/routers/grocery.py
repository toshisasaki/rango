
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.models import GroceryItem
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
    query = db.query(GroceryItem)
    if store_id:
        query = query.filter(GroceryItem.store_id == store_id)
    if is_checked is not None:
        query = query.filter(GroceryItem.is_checked == is_checked)
    return query.order_by(GroceryItem.category.asc(), GroceryItem.item_name.asc()).all()


@router.post("", response_model=GroceryItemOut, status_code=status.HTTP_201_CREATED)
def add_grocery_item(item_in: GroceryItemCreate, db: Session = Depends(get_db)):
    item = GroceryItem(**item_in.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.patch("/{item_id}", response_model=GroceryItemOut)
def update_grocery_item(
    item_id: int, item_in: GroceryItemUpdate, db: Session = Depends(get_db)
):
    item = db.query(GroceryItem).filter(GroceryItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Grocery item not found")

    data = item_in.model_dump(exclude_unset=True)
    for key, value in data.items():
        setattr(item, key, value)

    db.commit()
    db.refresh(item)
    return item


@router.delete("/clear-checked", status_code=status.HTTP_204_NO_CONTENT)
def clear_checked_items(db: Session = Depends(get_db)):
    db.query(GroceryItem).filter(GroceryItem.is_checked == True).delete()  # noqa: E712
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
