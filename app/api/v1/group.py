import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.database import get_db
from app.models import User, Reservation, GroupBooking, GroupBookingGuest
from app.auth import get_current_user

router = APIRouter(tags=["group"])


class GroupCreate(BaseModel):
    max_guests: int = 10


class GroupJoin(BaseModel):
    guest_name: str
    guest_email: str


@router.post("/reservations/{reservation_id}/group", status_code=201)
def create_group(reservation_id: int, data: GroupCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    reservation = db.query(Reservation).filter(Reservation.id == reservation_id, Reservation.user_id == current_user.id).first()
    if not reservation:
        raise HTTPException(status_code=404, detail="Reservation not found")
    existing = db.query(GroupBooking).filter(GroupBooking.reservation_id == reservation_id).first()
    if existing:
        return {"invite_code": existing.invite_code}
    group = GroupBooking(reservation_id=reservation_id, organizer_id=current_user.id, invite_code=uuid.uuid4().hex[:8], max_guests=data.max_guests)
    db.add(group)
    db.commit()
    db.refresh(group)
    return {"invite_code": group.invite_code, "message": "Group created"}


@router.get("/group/{invite_code}")
def get_group(invite_code: str, db: Session = Depends(get_db)):
    group = db.query(GroupBooking).filter(GroupBooking.invite_code == invite_code).first()
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")
    guests = db.query(GroupBookingGuest).filter(GroupBookingGuest.group_booking_id == group.id).all()
    return {
        "invite_code": group.invite_code, "max_guests": group.max_guests,
        "guests": [{"name": g.guest_name, "email": g.guest_email, "status": g.status} for g in guests],
    }


@router.post("/group/{invite_code}/join", status_code=201)
def join_group(invite_code: str, data: GroupJoin, db: Session = Depends(get_db)):
    group = db.query(GroupBooking).filter(GroupBooking.invite_code == invite_code).first()
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")
    count = db.query(GroupBookingGuest).filter(GroupBookingGuest.group_booking_id == group.id).count()
    if count >= group.max_guests:
        raise HTTPException(status_code=409, detail="Group is full")
    guest = GroupBookingGuest(group_booking_id=group.id, guest_name=data.guest_name, guest_email=data.guest_email, status="accepted")
    db.add(guest)
    db.commit()
    return {"message": "Joined group successfully"}
