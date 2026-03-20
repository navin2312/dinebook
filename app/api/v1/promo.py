from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from datetime import datetime
from app.database import get_db
from app.models import User, PromoCode, PromoUsage
from app.auth import get_current_user

router = APIRouter(prefix="/promo", tags=["promo"])


class PromoValidate(BaseModel):
    code: str


@router.post("/validate")
def validate_promo(data: PromoValidate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    promo = db.query(PromoCode).filter(PromoCode.code == data.code.upper(), PromoCode.is_active == True).first()
    if not promo:
        raise HTTPException(status_code=404, detail="Invalid promo code")
    now = datetime.utcnow()
    if now < promo.valid_from or now > promo.valid_until:
        raise HTTPException(status_code=400, detail="Promo code expired")
    if promo.max_uses and promo.current_uses >= promo.max_uses:
        raise HTTPException(status_code=400, detail="Promo code usage limit reached")
    used = db.query(PromoUsage).filter(PromoUsage.promo_code_id == promo.id, PromoUsage.user_id == current_user.id).first()
    if used:
        raise HTTPException(status_code=409, detail="You have already used this code")
    return {
        "valid": True, "code": promo.code, "discount_type": promo.discount_type,
        "discount_value": promo.discount_value, "description": promo.description,
    }
