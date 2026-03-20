from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, cast, Date
from app.database import get_db
from app.models import User, Reservation, Table, Review
from app.api.v1.admin.dashboard import require_admin

router = APIRouter(prefix="/admin/restaurants", tags=["admin"])


@router.get("/{rid}/analytics")
def restaurant_analytics(rid: int, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    total_bookings = db.query(func.count(Reservation.id)).join(Table).filter(Table.restaurant_id == rid).scalar()
    confirmed = db.query(func.count(Reservation.id)).join(Table).filter(Table.restaurant_id == rid, Reservation.status == "confirmed").scalar()
    cancelled = db.query(func.count(Reservation.id)).join(Table).filter(Table.restaurant_id == rid, Reservation.status == "cancelled").scalar()
    avg_rating = db.query(func.avg(Review.rating)).filter(Review.restaurant_id == rid).scalar()
    bookings_by_date = (
        db.query(cast(Reservation.date, Date), func.count(Reservation.id))
        .join(Table).filter(Table.restaurant_id == rid)
        .group_by(cast(Reservation.date, Date))
        .order_by(cast(Reservation.date, Date).desc())
        .limit(30).all()
    )
    return {
        "total_bookings": total_bookings,
        "confirmed": confirmed,
        "cancelled": cancelled,
        "cancellation_rate": round(cancelled / total_bookings * 100, 1) if total_bookings else 0,
        "avg_rating": round(float(avg_rating), 1) if avg_rating else 0,
        "bookings_by_date": [{"date": str(d), "count": c} for d, c in bookings_by_date],
    }
