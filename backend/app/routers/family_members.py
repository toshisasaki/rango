from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.models import FamilyMember
from app.schemas.schemas import FamilyMemberCreate, FamilyMemberOut, FamilyMemberUpdate

router = APIRouter(prefix="/family-members", tags=["family-members"])


@router.get("", response_model=list[FamilyMemberOut])
def get_family_members(db: Session = Depends(get_db)):
    return db.query(FamilyMember).order_by(FamilyMember.name.asc()).all()


@router.post("", response_model=FamilyMemberOut, status_code=status.HTTP_201_CREATED)
def create_family_member(member_in: FamilyMemberCreate, db: Session = Depends(get_db)):
    member = FamilyMember(**member_in.model_dump())
    db.add(member)
    db.commit()
    db.refresh(member)
    return member


@router.get("/{member_id}", response_model=FamilyMemberOut)
def get_family_member(member_id: int, db: Session = Depends(get_db)):
    member = db.query(FamilyMember).filter(FamilyMember.id == member_id).first()
    if not member:
        raise HTTPException(status_code=404, detail="Family member not found")
    return member


@router.put("/{member_id}", response_model=FamilyMemberOut)
def update_family_member(
    member_id: int, member_in: FamilyMemberUpdate, db: Session = Depends(get_db)
):
    member = db.query(FamilyMember).filter(FamilyMember.id == member_id).first()
    if not member:
        raise HTTPException(status_code=404, detail="Family member not found")

    data = member_in.model_dump(exclude_unset=True)
    for key, value in data.items():
        setattr(member, key, value)

    db.commit()
    db.refresh(member)
    return member


@router.delete("/{member_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_family_member(member_id: int, db: Session = Depends(get_db)):
    member = db.query(FamilyMember).filter(FamilyMember.id == member_id).first()
    if not member:
        raise HTTPException(status_code=404, detail="Family member not found")
    db.delete(member)
    db.commit()
    return None
