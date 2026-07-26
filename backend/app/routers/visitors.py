from datetime import date

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.models import DailyVisitor
from app.schemas.schemas import DailyVisitorCreate, DailyVisitorOut, DailyVisitorUpdate

router = APIRouter(prefix="/visitors", tags=["visitors"])


@router.get("", response_model=list[DailyVisitorOut])
def get_daily_visitors(
    start_date: date | None = None,
    end_date: date | None = None,
    db: Session = Depends(get_db),
):
    query = db.query(DailyVisitor)
    if start_date:
        query = query.filter(DailyVisitor.visit_date >= start_date)
    if end_date:
        query = query.filter(DailyVisitor.visit_date <= end_date)
    return query.order_by(DailyVisitor.visit_date.asc()).all()


@router.post("", response_model=DailyVisitorOut, status_code=status.HTTP_201_CREATED)
def create_or_update_daily_visitor(visitor_in: DailyVisitorCreate, db: Session = Depends(get_db)):
    existing = (
        db.query(DailyVisitor)
        .filter(DailyVisitor.visit_date == visitor_in.visit_date)
        .first()
    )

    if existing:
        existing.adult_visitors = visitor_in.adult_visitors
        existing.child_visitors = visitor_in.child_visitors
        existing.baby_visitors = visitor_in.baby_visitors
        existing.notes = visitor_in.notes
        db.commit()
        db.refresh(existing)
        return existing
    else:
        new_visitor = DailyVisitor(**visitor_in.model_dump())
        db.add(new_visitor)
        db.commit()
        db.refresh(new_visitor)
        return new_visitor


@router.put("/{visitor_id}", response_model=DailyVisitorOut)
def update_daily_visitor(
    visitor_id: int, visitor_in: DailyVisitorUpdate, db: Session = Depends(get_db)
):
    visitor = db.query(DailyVisitor).filter(DailyVisitor.id == visitor_id).first()
    if not visitor:
        raise HTTPException(status_code=404, detail="Daily visitor entry not found")

    data = visitor_in.model_dump(exclude_unset=True)
    for key, value in data.items():
        setattr(visitor, key, value)

    db.commit()
    db.refresh(visitor)
    return visitor


@router.delete("/{visitor_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_daily_visitor(visitor_id: int, db: Session = Depends(get_db)):
    visitor = db.query(DailyVisitor).filter(DailyVisitor.id == visitor_id).first()
    if not visitor:
        raise HTTPException(status_code=404, detail="Daily visitor entry not found")
    db.delete(visitor)
    db.commit()
    return None
