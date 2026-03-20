from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Restaurant

router = APIRouter(tags=["share"])


@router.get("/restaurants/{restaurant_id}/share")
def share_restaurant(restaurant_id: int, db: Session = Depends(get_db)):
    r = db.query(Restaurant).filter(Restaurant.id == restaurant_id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    text = f"Check out {r.name} on DineBook! {r.cuisine} in {r.city}"
    encoded = text.replace(" ", "%20")
    return {
        "text": text,
        "whatsapp": f"https://wa.me/?text={encoded}",
        "twitter": f"https://twitter.com/intent/tweet?text={encoded}",
    }
