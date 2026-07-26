
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.models import Inventory
from app.schemas.schemas import InventoryOut, InventoryUpdate

router = APIRouter(prefix="/inventory", tags=["inventory"])


class BulkAuditItem(BaseModel):
    ingredient_id: int
    status: str


class BulkAuditRequest(BaseModel):
    items: list[BulkAuditItem]


@router.get("", response_model=list[InventoryOut])
def get_inventory(status: str | None = None, db: Session = Depends(get_db)):
    query = db.query(Inventory)
    if status:
        query = query.filter(Inventory.status == status)
    return query.all()


@router.patch("/{inventory_id}", response_model=InventoryOut)
def update_inventory_status(
    inventory_id: int, status_in: InventoryUpdate, db: Session = Depends(get_db)
):
    item = db.query(Inventory).filter(Inventory.id == inventory_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Inventory item not found")

    item.status = status_in.status
    db.commit()
    db.refresh(item)
    return item


@router.post("/bulk-audit", response_model=list[InventoryOut])
def bulk_audit_inventory(audit_in: BulkAuditRequest, db: Session = Depends(get_db)):
    updated_items = []
    for update in audit_in.items:
        item = db.query(Inventory).filter(Inventory.ingredient_id == update.ingredient_id).first()
        if item:
            item.status = update.status
            updated_items.append(item)
        else:
            new_item = Inventory(ingredient_id=update.ingredient_id, status=update.status)
            db.add(new_item)
            updated_items.append(new_item)
    db.commit()
    return updated_items
