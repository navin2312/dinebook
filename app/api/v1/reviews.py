from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User
from app.schemas import ReviewCreate, ReviewResponse
from app.services.review_service import create_review
from app.auth import get_current_user

router = APIRouter(tags=["reviews"])


@router.post("/reviews", status_code=201)
def add_review(
    data: ReviewCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    review = create_review(db, data, current_user.id)
    db.refresh(review)
    return {
        "review": ReviewResponse(
            id=review.id,
            restaurant_id=review.restaurant_id,
            user_id=review.user_id,
            user_name=current_user.full_name,
            rating=review.rating,
            comment=review.comment,
            created_at=review.created_at,
        )
    }
