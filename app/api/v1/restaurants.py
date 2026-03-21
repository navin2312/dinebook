import re
import datetime as dt
import logging
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User
from app.schemas import (
    RestaurantCard, RestaurantDetail, ReviewResponse,
    ReservationResponse, BookRequest, SlotInfo,
)
from app.services.restaurant_service import (
    search_restaurants, get_restaurant_detail, get_available_slots,
)
from app.services.review_service import get_reviews
from app.services.booking_service import auto_book
from app.auth import get_current_user

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/restaurants", tags=["restaurants"])
TIME_SLOT_RE = re.compile(r"^\d{2}:\d{2}$")


@router.get("")
def list_restaurants(
    q: str | None = Query(None),
    cuisine: str | None = Query(None),
    price_range: int | None = Query(None, alias="priceRange"),
    min_rating: float | None = Query(None, alias="minRating"),
    city: str | None = Query(None),
    sort_by: str = Query("rating", alias="sortBy"),
    limit: int = Query(20),
    offset: int = Query(0),
    db: Session = Depends(get_db),
):
    restaurants, total = search_restaurants(
        db, q=q, cuisine=cuisine, price_range=price_range,
        min_rating=min_rating, city=city, sort_by=sort_by,
        limit=limit, offset=offset,
    )
    return {
        "restaurants": [RestaurantCard.model_validate(r) for r in restaurants],
        "total": total,
    }


@router.get("/{restaurant_id}")
def restaurant_detail(restaurant_id: int, db: Session = Depends(get_db)):
    restaurant = get_restaurant_detail(db, restaurant_id)
    reviews_list, review_total = get_reviews(db, restaurant_id, limit=5)
    return {
        "restaurant": RestaurantDetail.model_validate(restaurant),
        "reviews": [
            ReviewResponse(
                id=r.id,
                restaurant_id=r.restaurant_id,
                user_id=r.user_id,
                user_name=r.user.full_name if r.user else "Anonymous",
                rating=r.rating,
                comment=r.comment,
                created_at=r.created_at,
            )
            for r in reviews_list
        ],
        "review_total": review_total,
    }


@router.get("/{restaurant_id}/available-slots")
def available_slots(
    restaurant_id: int,
    date: dt.date = Query(...),
    party_size: int = Query(1, alias="partySize"),
    db: Session = Depends(get_db),
):
    slots = get_available_slots(db, restaurant_id, date, party_size)
    return {"slots": [SlotInfo(**s) for s in slots]}


@router.get("/{restaurant_id}/reviews")
def restaurant_reviews(
    restaurant_id: int,
    limit: int = Query(20),
    offset: int = Query(0),
    sort_by: str = Query("newest", alias="sortBy"),
    db: Session = Depends(get_db),
):
    reviews_list, total = get_reviews(db, restaurant_id, limit, offset, sort_by)
    return {
        "reviews": [
            ReviewResponse(
                id=r.id,
                restaurant_id=r.restaurant_id,
                user_id=r.user_id,
                user_name=r.user.full_name if r.user else "Anonymous",
                rating=r.rating,
                comment=r.comment,
                created_at=r.created_at,
            )
            for r in reviews_list
        ],
        "total": total,
    }


@router.post("/{restaurant_id}/book", status_code=201)
def book_restaurant(
    restaurant_id: int,
    data: BookRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if data.party_size < 1 or data.party_size > 20:
        raise HTTPException(status_code=422, detail="Party size must be between 1 and 20")
    if not TIME_SLOT_RE.match(data.time_slot):
        raise HTTPException(status_code=422, detail="Invalid time slot format, expected HH:MM")
    if not data.guest_name or len(data.guest_name.strip()) < 2:
        raise HTTPException(status_code=422, detail="Guest name is required")
    if data.date < dt.date.today():
        raise HTTPException(status_code=422, detail="Cannot book for a past date")

    try:
        hour, minute = map(int, data.time_slot.split(":"))
        start_time = dt.datetime.combine(data.date, dt.time(hour, minute))
    except (ValueError, TypeError):
        raise HTTPException(status_code=422, detail="Invalid time slot")

    end_time = start_time + dt.timedelta(hours=1)

    reservation = auto_book(
        db, restaurant_id, data.date, start_time, end_time,
        data.party_size, current_user.id, data.guest_name.strip(), data.guest_email.strip(),
    )
    logger.info(f"Booking created: reservation={reservation.id} user={current_user.id}")
    return {"reservation": ReservationResponse.model_validate(reservation)}
