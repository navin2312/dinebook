from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from datetime import datetime, timedelta
from app.database import get_db
from app.models import User, SubscriptionPlan, UserSubscription
from app.auth import get_current_user

router = APIRouter(prefix="/subscriptions", tags=["subscriptions"])


class SubscribeRequest(BaseModel):
    plan_slug: str
    billing: str = "monthly"


@router.get("/plans")
def list_plans(db: Session = Depends(get_db)):
    plans = db.query(SubscriptionPlan).filter(SubscriptionPlan.is_active == True).all()
    return {"plans": [{"id": p.id, "name": p.name, "slug": p.slug, "price_monthly": p.price_monthly, "price_yearly": p.price_yearly, "features": p.features_json} for p in plans]}


@router.post("/subscribe", status_code=201)
def subscribe(data: SubscribeRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    plan = db.query(SubscriptionPlan).filter(SubscriptionPlan.slug == data.plan_slug).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")
    existing = db.query(UserSubscription).filter(UserSubscription.user_id == current_user.id, UserSubscription.status == "active").first()
    if existing:
        existing.status = "cancelled"
    days = 365 if data.billing == "yearly" else 30
    sub = UserSubscription(user_id=current_user.id, plan_id=plan.id, expires_at=datetime.utcnow() + timedelta(days=days))
    db.add(sub)
    db.commit()
    return {"message": f"Subscribed to {plan.name}"}


@router.get("/my")
def my_subscription(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    sub = db.query(UserSubscription).filter(UserSubscription.user_id == current_user.id, UserSubscription.status == "active").first()
    if not sub:
        return {"subscription": None}
    plan = db.query(SubscriptionPlan).filter(SubscriptionPlan.id == sub.plan_id).first()
    return {"subscription": {"plan": plan.name, "status": sub.status, "expires_at": sub.expires_at}}
