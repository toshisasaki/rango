from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.models import MealReview
from app.schemas.schemas import MealReviewCreate, MealReviewOut
from app.services.review_service import process_meal_review

router = APIRouter(prefix="/reviews", tags=["reviews"])


@router.get("", response_model=list[MealReviewOut])
def get_meal_reviews(db: Session = Depends(get_db)):
    return db.query(MealReview).order_by(MealReview.review_date.desc()).all()


@router.post("", response_model=MealReviewOut, status_code=status.HTTP_201_CREATED)
def create_meal_review(review_in: MealReviewCreate, db: Session = Depends(get_db)):
    return process_meal_review(db, review_in)


@router.get("/{review_id}", response_model=MealReviewOut)
def get_meal_review(review_id: int, db: Session = Depends(get_db)):
    review = db.query(MealReview).filter(MealReview.id == review_id).first()
    if not review:
        raise HTTPException(status_code=404, detail="Meal review not found")
    return review
