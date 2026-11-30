from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.models import Store
from app.schemas.schemas import StoreCreate, StoreOut, StoreUpdate

router = APIRouter(prefix="/stores", tags=["stores"])


@router.get("", response_model=list[StoreOut])
def get_stores(db: Session = Depends(get_db)):
    return db.query(Store).order_by(Store.name.asc()).all()


@router.post("", response_model=StoreOut, status_code=status.HTTP_201_CREATED)
def create_store(store_in: StoreCreate, db: Session = Depends(get_db)):
    existing = db.query(Store).filter(Store.name == store_in.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="Store with this name already exists")

    if store_in.is_default:
        db.query(Store).update({Store.is_default: False})

    store = Store(**store_in.model_dump())
    db.add(store)
    db.commit()
    db.refresh(store)
    return store


@router.get("/{store_id}", response_model=StoreOut)
def get_store(store_id: int, db: Session = Depends(get_db)):
    store = db.query(Store).filter(Store.id == store_id).first()
    if not store:
        raise HTTPException(status_code=404, detail="Store not found")
    return store


@router.put("/{store_id}", response_model=StoreOut)
def update_store(store_id: int, store_in: StoreUpdate, db: Session = Depends(get_db)):
    store = db.query(Store).filter(Store.id == store_id).first()
    if not store:
        raise HTTPException(status_code=404, detail="Store not found")

    data = store_in.model_dump(exclude_unset=True)
    if "name" in data and data["name"] != store.name:
        dup = db.query(Store).filter(Store.name == data["name"], Store.id != store_id).first()
        if dup:
            raise HTTPException(status_code=400, detail="Store with this name already exists")

    if data.get("is_default"):
        db.query(Store).filter(Store.id != store_id).update({Store.is_default: False})

    for key, value in data.items():
        setattr(store, key, value)

    db.commit()
    db.refresh(store)
    return store


@router.delete("/{store_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_store(store_id: int, db: Session = Depends(get_db)):
    store = db.query(Store).filter(Store.id == store_id).first()
    if not store:
        raise HTTPException(status_code=404, detail="Store not found")
    db.delete(store)
    db.commit()
    return None
