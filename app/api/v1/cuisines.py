from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app.models import Restaurant
from app.schemas import RestaurantCard

router = APIRouter(prefix="/cuisines", tags=["cuisines"])


@router.get("")
def list_cuisines(db: Session = Depends(get_db)):
    results = (
        db.query(Restaurant.cuisine, func.count(Restaurant.id))
        .filter(Restaurant.is_active == True)
        .group_by(Restaurant.cuisine)
        .order_by(func.count(Restaurant.id).desc())
        .all()
    )
    return {"cuisines": [{"name": name, "count": count} for name, count in results]}


@router.get("/{cuisine_name}/restaurants")
def cuisine_restaurants(
    cuisine_name: str,
    limit: int = Query(20),
    offset: int = Query(0),
    db: Session = Depends(get_db),
):
    query = db.query(Restaurant).filter(Restaurant.is_active == True, Restaurant.cuisine.ilike(f"%{cuisine_name}%"))
    total = query.count()
    restaurants = query.order_by(Restaurant.rating.desc()).offset(offset).limit(limit).all()
    return {"restaurants": [RestaurantCard.model_validate(r) for r in restaurants], "total": total, "cuisine": cuisine_name}
