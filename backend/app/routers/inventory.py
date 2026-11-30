from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models.models import Ingredient, Inventory
from app.schemas.schemas import BulkAuditRequest, InventoryOut, InventoryUpdate

router = APIRouter(prefix="/inventory", tags=["inventory"])


@router.get("", response_model=list[InventoryOut])
def get_inventory(status: str | None = None, db: Session = Depends(get_db)):
    query = db.query(Inventory).options(
        joinedload(Inventory.ingredient).joinedload(Ingredient.default_store)
    )
    if status:
        query = query.filter(Inventory.status == status)
    return query.all()


@router.patch("/{inventory_id}", response_model=InventoryOut)
def update_inventory_status(
    inventory_id: int, status_in: InventoryUpdate, db: Session = Depends(get_db)
):
    item = (
        db.query(Inventory)
        .options(joinedload(Inventory.ingredient).joinedload(Ingredient.default_store))
        .filter(Inventory.id == inventory_id)
        .first()
    )
    if not item:
        raise HTTPException(status_code=404, detail="Inventory item not found")

    item.status = status_in.status
    db.commit()
    db.refresh(item)
    return item


@router.post("/bulk-audit", response_model=list[InventoryOut])
def bulk_audit_inventory(audit_in: BulkAuditRequest, db: Session = Depends(get_db)):
    if not audit_in.items:
        return []

    requested_ids = {u.ingredient_id for u in audit_in.items}
    existing_ing_ids = {
        row.id for row in db.query(Ingredient.id).filter(Ingredient.id.in_(requested_ids)).all()
    }
    missing = requested_ids - existing_ing_ids
    if missing:
        raise HTTPException(
            status_code=404,
            detail=f"Ingredient(s) not found: {sorted(missing)}",
        )

    existing_inv = {
        inv.ingredient_id: inv
        for inv in db.query(Inventory)
        .options(joinedload(Inventory.ingredient).joinedload(Ingredient.default_store))
        .filter(Inventory.ingredient_id.in_(requested_ids))
        .all()
    }

    updated_items: list[Inventory] = []
    for update in audit_in.items:
        item = existing_inv.get(update.ingredient_id)
        if item:
            item.status = update.status
            updated_items.append(item)
        else:
            new_item = Inventory(ingredient_id=update.ingredient_id, status=update.status)
            db.add(new_item)
            existing_inv[update.ingredient_id] = new_item
            updated_items.append(new_item)

    db.commit()
    for item in updated_items:
        db.refresh(item)
    return updated_items
