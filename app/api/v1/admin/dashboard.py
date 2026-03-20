from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app.models import User, Restaurant, Reservation, Review
from app.auth import get_current_user

router = APIRouter(prefix="/admin", tags=["admin"])


def require_admin(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> User:
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user


@router.get("/dashboard")
def dashboard_overview(db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    total_users = db.query(func.count(User.id)).scalar()
    total_restaurants = db.query(func.count(Restaurant.id)).scalar()
    total_reservations = db.query(func.count(Reservation.id)).scalar()
    total_reviews = db.query(func.count(Review.id)).scalar()
    confirmed = db.query(func.count(Reservation.id)).filter(Reservation.status == "confirmed").scalar()
    cancelled = db.query(func.count(Reservation.id)).filter(Reservation.status == "cancelled").scalar()
    avg_rating = db.query(func.avg(Review.rating)).scalar()
    return {
        "total_users": total_users,
        "total_restaurants": total_restaurants,
        "total_reservations": total_reservations,
        "total_reviews": total_reviews,
        "confirmed_reservations": confirmed,
        "cancelled_reservations": cancelled,
        "avg_rating": round(float(avg_rating), 1) if avg_rating else 0,
    }
