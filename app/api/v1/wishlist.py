from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User, Wishlist, Restaurant
from app.auth import get_current_user
from app.schemas import RestaurantCard

router = APIRouter(tags=["wishlist"])


@router.get("/wishlist")
def get_wishlist(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    entries = (
        db.query(Restaurant)
        .join(Wishlist, Wishlist.restaurant_id == Restaurant.id)
        .filter(Wishlist.user_id == current_user.id)
        .all()
    )
    return {"restaurants": [RestaurantCard.model_validate(r) for r in entries]}


@router.post("/wishlist/{restaurant_id}", status_code=201)
def add_to_wishlist(restaurant_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    existing = db.query(Wishlist).filter(Wishlist.user_id == current_user.id, Wishlist.restaurant_id == restaurant_id).first()
    if existing:
        raise HTTPException(status_code=409, detail="Already in wishlist")
    db.add(Wishlist(user_id=current_user.id, restaurant_id=restaurant_id))
    db.commit()
    return {"message": "Added to wishlist"}


@router.delete("/wishlist/{restaurant_id}")
def remove_from_wishlist(restaurant_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    entry = db.query(Wishlist).filter(Wishlist.user_id == current_user.id, Wishlist.restaurant_id == restaurant_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Not in wishlist")
    db.delete(entry)
    db.commit()
    return {"message": "Removed from wishlist"}
