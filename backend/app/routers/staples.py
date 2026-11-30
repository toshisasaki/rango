from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.models import Store, StoreStaple
from app.schemas.schemas import StoreStapleCreate, StoreStapleOut

router = APIRouter(prefix="/staples", tags=["staples"])


@router.get("", response_model=list[StoreStapleOut])
def get_store_staples(store_id: int | None = None, db: Session = Depends(get_db)):
    query = db.query(StoreStaple)
    if store_id:
        query = query.filter(StoreStaple.store_id == store_id)
    return query.order_by(StoreStaple.item_name.asc()).all()


@router.post("", response_model=StoreStapleOut, status_code=status.HTTP_201_CREATED)
def create_store_staple(staple_in: StoreStapleCreate, db: Session = Depends(get_db)):
    if not db.query(Store.id).filter(Store.id == staple_in.store_id).first():
        raise HTTPException(status_code=404, detail="Store not found")

    existing = (
        db.query(StoreStaple)
        .filter(
            StoreStaple.store_id == staple_in.store_id,
            StoreStaple.item_name == staple_in.item_name,
        )
        .first()
    )
    if existing:
        raise HTTPException(status_code=400, detail="Staple item already exists for this store")

    staple = StoreStaple(**staple_in.model_dump())
    db.add(staple)
    db.commit()
    db.refresh(staple)
    return staple


@router.delete("/{staple_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_store_staple(staple_id: int, db: Session = Depends(get_db)):
    staple = db.query(StoreStaple).filter(StoreStaple.id == staple_id).first()
    if not staple:
        raise HTTPException(status_code=404, detail="Store staple not found")
    db.delete(staple)
    db.commit()
    return None
