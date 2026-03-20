from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.database import get_db
from app.models import User, PushSubscription
from app.auth import get_current_user
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/notifications", tags=["notifications"])


class PushSubscribe(BaseModel):
    subscription_json: str


@router.post("/subscribe", status_code=201)
def subscribe_push(data: PushSubscribe, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    sub = PushSubscription(user_id=current_user.id, subscription_json=data.subscription_json)
    db.add(sub)
    db.commit()
    logger.info(f"[Push Stub] Stored subscription for user {current_user.id}")
    return {"message": "Push subscription stored"}
