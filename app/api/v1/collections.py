from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Collection, CollectionRestaurant, Restaurant
from app.schemas import RestaurantCard

router = APIRouter(prefix="/collections", tags=["collections"])


@router.get("")
def list_collections(db: Session = Depends(get_db)):
    collections = db.query(Collection).filter(Collection.is_featured == True).all()
    return {"collections": [{"id": c.id, "name": c.name, "slug": c.slug, "description": c.description, "image_url": c.image_url} for c in collections]}


@router.get("/{slug}")
def get_collection(slug: str, db: Session = Depends(get_db)):
    collection = db.query(Collection).filter(Collection.slug == slug).first()
    if not collection:
        raise HTTPException(status_code=404, detail="Collection not found")
    restaurants = (
        db.query(Restaurant)
        .join(CollectionRestaurant, CollectionRestaurant.restaurant_id == Restaurant.id)
        .filter(CollectionRestaurant.collection_id == collection.id)
        .order_by(CollectionRestaurant.sort_order)
        .all()
    )
    return {
        "collection": {"id": collection.id, "name": collection.name, "slug": collection.slug, "description": collection.description, "image_url": collection.image_url},
        "restaurants": [RestaurantCard.model_validate(r) for r in restaurants],
    }
