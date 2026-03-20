from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel
from datetime import date
from app.database import get_db
from app.models import User, Event, EventBooking
from app.auth import get_current_user

router = APIRouter(prefix="/events", tags=["events"])


class EventBookRequest(BaseModel):
    attendee_count: int = 1


@router.get("")
def list_events(db: Session = Depends(get_db)):
    events = db.query(Event).filter(Event.is_active == True, Event.event_date >= date.today()).order_by(Event.event_date).all()
    return {"events": [{
        "id": e.id, "restaurant_id": e.restaurant_id, "title": e.title, "description": e.description,
        "event_date": str(e.event_date), "start_time": e.start_time, "end_time": e.end_time,
        "max_attendees": e.max_attendees, "ticket_price": e.ticket_price, "image_url": e.image_url,
        "booked": sum(1 for _ in db.query(EventBooking).filter(EventBooking.event_id == e.id, EventBooking.status == "confirmed").all()),
    } for e in events]}


@router.get("/{event_id}")
def get_event(event_id: int, db: Session = Depends(get_db)):
    e = db.query(Event).filter(Event.id == event_id).first()
    if not e:
        raise HTTPException(status_code=404, detail="Event not found")
    booked = db.query(EventBooking).filter(EventBooking.event_id == event_id, EventBooking.status == "confirmed").count()
    return {"event": {"id": e.id, "restaurant_id": e.restaurant_id, "title": e.title, "description": e.description, "event_date": str(e.event_date), "start_time": e.start_time, "end_time": e.end_time, "max_attendees": e.max_attendees, "ticket_price": e.ticket_price, "image_url": e.image_url, "spots_left": e.max_attendees - booked}}


@router.post("/{event_id}/book", status_code=201)
def book_event(event_id: int, data: EventBookRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    e = db.query(Event).filter(Event.id == event_id, Event.is_active == True).first()
    if not e:
        raise HTTPException(status_code=404, detail="Event not found")
    booked = db.query(EventBooking).filter(EventBooking.event_id == event_id, EventBooking.status == "confirmed").count()
    if booked + data.attendee_count > e.max_attendees:
        raise HTTPException(status_code=409, detail="Not enough spots available")
    booking = EventBooking(event_id=event_id, user_id=current_user.id, attendee_count=data.attendee_count)
    db.add(booking)
    db.commit()
    return {"message": "Event booked", "booking_id": booking.id}
