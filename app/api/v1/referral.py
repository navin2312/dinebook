import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.database import get_db
from app.models import User, Referral, LoyaltyAccount, LoyaltyTransaction
from app.auth import get_current_user

router = APIRouter(prefix="/referral", tags=["referral"])


class ReferralApply(BaseModel):
    code: str


@router.get("/code")
def get_referral_code(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if not current_user.referral_code:
        current_user.referral_code = f"DINE{uuid.uuid4().hex[:6].upper()}"
        db.commit()
    return {"referral_code": current_user.referral_code}


@router.post("/apply")
def apply_referral(data: ReferralApply, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    existing = db.query(Referral).filter(Referral.referred_id == current_user.id).first()
    if existing:
        raise HTTPException(status_code=409, detail="You already used a referral code")
    referrer = db.query(User).filter(User.referral_code == data.code).first()
    if not referrer:
        raise HTTPException(status_code=404, detail="Invalid referral code")
    if referrer.id == current_user.id:
        raise HTTPException(status_code=400, detail="Cannot refer yourself")
    referral = Referral(referrer_id=referrer.id, referred_id=current_user.id, referral_code=data.code)
    db.add(referral)
    for uid, desc in [(referrer.id, "Referral bonus - friend joined"), (current_user.id, "Welcome bonus - referral")]:
        account = db.query(LoyaltyAccount).filter(LoyaltyAccount.user_id == uid).first()
        if not account:
            account = LoyaltyAccount(user_id=uid)
            db.add(account)
            db.flush()
        account.points_balance += 500
        account.lifetime_points += 500
        db.add(LoyaltyTransaction(account_id=account.id, points=500, description=desc, reference_type="referral"))
    referral.bonus_points_awarded = True
    db.commit()
    return {"message": "Referral applied! Both you and your friend earned 500 points"}
