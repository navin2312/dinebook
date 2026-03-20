from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from datetime import datetime
from app.database import get_db
from app.models import User, DynamicPriceRule, PromoCode
from app.api.v1.admin.dashboard import require_admin

router = APIRouter(prefix="/admin", tags=["admin"])


class PriceRuleCreate(BaseModel):
    restaurant_id: int
    day_of_week: int | None = None
    time_start: str | None = None
    time_end: str | None = None
    multiplier: float = 1.0


class PromoCreate(BaseModel):
    code: str
    description: str | None = None
    discount_type: str = "percent"
    discount_value: float = 10
    max_uses: int | None = None
    valid_from: datetime
    valid_until: datetime


@router.get("/pricing/{rid}")
def get_rules(rid: int, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    rules = db.query(DynamicPriceRule).filter(DynamicPriceRule.restaurant_id == rid).all()
    return {"rules": [{"id": r.id, "day_of_week": r.day_of_week, "time_start": r.time_start, "time_end": r.time_end, "multiplier": r.multiplier} for r in rules]}


@router.post("/pricing", status_code=201)
def create_rule(data: PriceRuleCreate, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    rule = DynamicPriceRule(**data.model_dump())
    db.add(rule)
    db.commit()
    return {"rule_id": rule.id}


@router.get("/promos")
def list_promos(db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    promos = db.query(PromoCode).order_by(PromoCode.id).all()
    return {"promos": [{"id": p.id, "code": p.code, "discount_type": p.discount_type, "discount_value": p.discount_value, "current_uses": p.current_uses, "max_uses": p.max_uses} for p in promos]}


@router.post("/promos", status_code=201)
def create_promo(data: PromoCreate, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    promo = PromoCode(**data.model_dump())
    db.add(promo)
    db.commit()
    return {"promo_id": promo.id}
