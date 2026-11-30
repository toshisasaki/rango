from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.models import FreezerInventory, Recipe
from app.schemas.schemas import FreezerCreate, FreezerOut, FreezerUpdate

router = APIRouter(prefix="/freezer", tags=["freezer"])


@router.get("", response_model=list[FreezerOut])
def get_freezer_items(db: Session = Depends(get_db)):
    return db.query(FreezerInventory).order_by(FreezerInventory.date_frozen.desc()).all()


@router.post("", response_model=FreezerOut, status_code=status.HTTP_201_CREATED)
def create_freezer_item(item_in: FreezerCreate, db: Session = Depends(get_db)):
    if item_in.recipe_id is not None:
        if not db.query(Recipe.id).filter(Recipe.id == item_in.recipe_id).first():
            raise HTTPException(status_code=404, detail="Recipe not found")

    data = item_in.model_dump()
    if data.get("date_frozen") is None:
        data.pop("date_frozen")
    item = FreezerInventory(**data)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.put("/{freezer_id}", response_model=FreezerOut)
def update_freezer_item(
    freezer_id: int, item_in: FreezerUpdate, db: Session = Depends(get_db)
):
    item = db.query(FreezerInventory).filter(FreezerInventory.id == freezer_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Freezer item not found")

    data = item_in.model_dump(exclude_unset=True)
    for key, value in data.items():
        setattr(item, key, value)

    db.commit()
    db.refresh(item)
    return item


@router.delete("/{freezer_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_freezer_item(freezer_id: int, db: Session = Depends(get_db)):
    item = db.query(FreezerInventory).filter(FreezerInventory.id == freezer_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Freezer item not found")
    db.delete(item)
    db.commit()
    return None
