from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.database import get_db
from app.models import User, LoyaltyAccount, LoyaltyTransaction
from app.auth import get_current_user

router = APIRouter(prefix="/loyalty", tags=["loyalty"])


class RedeemRequest(BaseModel):
    points: int


@router.get("")
def get_loyalty(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    account = db.query(LoyaltyAccount).filter(LoyaltyAccount.user_id == current_user.id).first()
    if not account:
        account = LoyaltyAccount(user_id=current_user.id)
        db.add(account)
        db.commit()
        db.refresh(account)
    transactions = db.query(LoyaltyTransaction).filter(LoyaltyTransaction.account_id == account.id).order_by(LoyaltyTransaction.created_at.desc()).limit(20).all()
    return {
        "points_balance": account.points_balance,
        "lifetime_points": account.lifetime_points,
        "tier": account.tier,
        "transactions": [{"id": t.id, "points": t.points, "description": t.description, "type": t.reference_type, "created_at": t.created_at} for t in transactions],
    }


@router.post("/redeem")
def redeem_points(data: RedeemRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    account = db.query(LoyaltyAccount).filter(LoyaltyAccount.user_id == current_user.id).first()
    if not account or account.points_balance < data.points:
        raise HTTPException(status_code=400, detail="Insufficient points")
    account.points_balance -= data.points
    tx = LoyaltyTransaction(account_id=account.id, points=-data.points, description="Points redeemed", reference_type="redemption")
    db.add(tx)
    db.commit()
    return {"message": f"Redeemed {data.points} points", "new_balance": account.points_balance}
