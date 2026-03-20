from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.database import get_db
from app.models import User, Restaurant
from app.api.v1.admin.dashboard import require_admin

router = APIRouter(prefix="/admin/restaurants", tags=["admin"])


class RestaurantUpdate(BaseModel):
    name: str | None = None
    cuisine: str | None = None
    description: str | None = None
    address: str | None = None
    city: str | None = None
    price_range: int | None = None
    discount_percent: int | None = None
    opening_time: str | None = None
    closing_time: str | None = None
    is_active: bool | None = None


@router.get("/")
def list_restaurants(db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    restaurants = db.query(Restaurant).order_by(Restaurant.id).all()
    return {"restaurants": [
        {
            "id": r.id, "name": r.name, "cuisine": r.cuisine, "city": r.city,
            "rating": r.rating, "is_active": r.is_active, "discount_percent": r.discount_percent,
        }
        for r in restaurants
    ]}


@router.patch("/{rid}")
def update_restaurant(
    rid: int, data: RestaurantUpdate,
    db: Session = Depends(get_db), admin: User = Depends(require_admin),
):
    restaurant = db.query(Restaurant).filter(Restaurant.id == rid).first()
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(restaurant, field, value)
    db.commit()
    db.refresh(restaurant)
    return {"message": "Restaurant updated", "id": restaurant.id}


@router.delete("/{rid}")
def delete_restaurant(rid: int, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    restaurant = db.query(Restaurant).filter(Restaurant.id == rid).first()
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    restaurant.is_active = False
    db.commit()
    return {"message": "Restaurant deactivated"}
