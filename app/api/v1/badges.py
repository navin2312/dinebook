from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app.models import User, Badge, UserBadge, Review, Reservation
from app.auth import get_current_user

router = APIRouter(tags=["badges"])


@router.get("/badges")
def list_badges(db: Session = Depends(get_db)):
    badges = db.query(Badge).all()
    return {"badges": [{"id": b.id, "name": b.name, "slug": b.slug, "description": b.description, "icon": b.icon, "criteria_type": b.criteria_type, "criteria_value": b.criteria_value} for b in badges]}


@router.get("/leaderboard")
def leaderboard(db: Session = Depends(get_db)):
    top_reviewers = (
        db.query(User.id, User.full_name, func.count(Review.id).label("count"))
        .join(Review, Review.user_id == User.id)
        .group_by(User.id, User.full_name)
        .order_by(func.count(Review.id).desc())
        .limit(10).all()
    )
    top_diners = (
        db.query(User.id, User.full_name, func.count(Reservation.id).label("count"))
        .join(Reservation, Reservation.user_id == User.id)
        .filter(Reservation.status == "confirmed")
        .group_by(User.id, User.full_name)
        .order_by(func.count(Reservation.id).desc())
        .limit(10).all()
    )
    return {
        "top_reviewers": [{"user_id": r[0], "name": r[1], "review_count": r[2]} for r in top_reviewers],
        "top_diners": [{"user_id": r[0], "name": r[1], "booking_count": r[2]} for r in top_diners],
    }
