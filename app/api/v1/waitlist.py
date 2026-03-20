from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.database import get_db
from app.models import User, WaitlistEntry
from app.auth import get_current_user

router = APIRouter(tags=["waitlist"])


class WaitlistRequest(BaseModel):
    date: str
    preferred_time: str
    party_size: int


@router.post("/restaurants/{restaurant_id}/waitlist", status_code=201)
def join_waitlist(restaurant_id: int, data: WaitlistRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    existing = db.query(WaitlistEntry).filter(
        WaitlistEntry.user_id == current_user.id, WaitlistEntry.restaurant_id == restaurant_id,
        WaitlistEntry.date == data.date, WaitlistEntry.status == "waiting"
    ).first()
    if existing:
        raise HTTPException(status_code=409, detail="Already on waitlist for this date")
    entry = WaitlistEntry(restaurant_id=restaurant_id, user_id=current_user.id, date=data.date, preferred_time=data.preferred_time, party_size=data.party_size)
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return {"message": "Added to waitlist", "entry_id": entry.id}


@router.get("/waitlist/my")
def my_waitlist(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    entries = db.query(WaitlistEntry).filter(WaitlistEntry.user_id == current_user.id).order_by(WaitlistEntry.created_at.desc()).all()
    return {"entries": [{"id": e.id, "restaurant_id": e.restaurant_id, "date": str(e.date), "preferred_time": e.preferred_time, "party_size": e.party_size, "status": e.status} for e in entries]}


@router.delete("/waitlist/{entry_id}")
def leave_waitlist(entry_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    entry = db.query(WaitlistEntry).filter(WaitlistEntry.id == entry_id, WaitlistEntry.user_id == current_user.id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Waitlist entry not found")
    db.delete(entry)
    db.commit()
    return {"message": "Removed from waitlist"}
