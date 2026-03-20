from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app.models import User, Restaurant, Reservation, Table
from app.auth import get_current_user
from app.schemas import RestaurantCard

router = APIRouter(tags=["recommendations"])


@router.get("/recommendations")
def get_recommendations(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    booked_restaurant_ids = (
        db.query(Restaurant.id)
        .join(Table, Table.restaurant_id == Restaurant.id)
        .join(Reservation, Reservation.table_id == Table.id)
        .filter(Reservation.user_id == current_user.id)
        .distinct().all()
    )
    booked_ids = [r[0] for r in booked_restaurant_ids]
    booked_cuisines = (
        db.query(Restaurant.cuisine)
        .filter(Restaurant.id.in_(booked_ids))
        .distinct().all()
    )
    cuisine_names = [c[0] for c in booked_cuisines]
    query = db.query(Restaurant).filter(Restaurant.is_active == True)
    if booked_ids:
        query = query.filter(Restaurant.id.notin_(booked_ids))
    if cuisine_names:
        query = query.filter(Restaurant.cuisine.in_(cuisine_names))
    recommendations = query.order_by(Restaurant.rating.desc()).limit(6).all()
    if len(recommendations) < 6:
        extra = db.query(Restaurant).filter(Restaurant.is_active == True, Restaurant.id.notin_(booked_ids + [r.id for r in recommendations])).order_by(Restaurant.rating.desc()).limit(6 - len(recommendations)).all()
        recommendations.extend(extra)
    return {"restaurants": [RestaurantCard.model_validate(r) for r in recommendations]}
