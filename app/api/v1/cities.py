from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import City

router = APIRouter(tags=["cities"])


@router.get("/cities")
def list_cities(db: Session = Depends(get_db)):
    cities = db.query(City).filter(City.is_active == True).order_by(City.name).all()
    return {"cities": [{"id": c.id, "name": c.name, "slug": c.slug} for c in cities]}
