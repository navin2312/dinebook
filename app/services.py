import datetime as dt
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func
from fastapi import HTTPException
from app.models import Restaurant, Table, Reservation, Review
from app.schemas import ReservationCreate, ReservationUpdate, ReviewCreate
from app.email import send_confirmation_email, send_cancellation_email


# ── Restaurant Services ───────────────────────────────

def search_restaurants(
    db: Session,
    q: str | None = None,
    cuisine: str | None = None,
    price_range: int | None = None,
    min_rating: float | None = None,
    city: str | None = None,
    sort_by: str = "rating",
    limit: int = 20,
    offset: int = 0,
):
    query = db.query(Restaurant).filter(Restaurant.is_active == True)

    if q:
        query = query.filter(Restaurant.name.ilike(f"%{q}%"))
    if cuisine:
        query = query.filter(Restaurant.cuisine.ilike(f"%{cuisine}%"))
    if price_range:
        query = query.filter(Restaurant.price_range == price_range)
    if min_rating:
        query = query.filter(Restaurant.rating >= min_rating)
    if city:
        query = query.filter(Restaurant.city.ilike(f"%{city}%"))

    total = query.count()

    if sort_by == "rating":
        query = query.order_by(Restaurant.rating.desc())
    elif sort_by == "price_asc":
        query = query.order_by(Restaurant.price_range.asc())
    elif sort_by == "price_desc":
        query = query.order_by(Restaurant.price_range.desc())
    elif sort_by == "discount":
        query = query.order_by(Restaurant.discount_percent.desc())
    else:
        query = query.order_by(Restaurant.rating.desc())

    restaurants = query.offset(offset).limit(limit).all()
    return restaurants, total


def get_restaurant_detail(db: Session, restaurant_id: int):
    restaurant = (
        db.query(Restaurant)
        .options(joinedload(Restaurant.tables))
        .filter(Restaurant.id == restaurant_id, Restaurant.is_active == True)
        .first()
    )
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    return restaurant


def get_available_slots(
    db: Session,
    restaurant_id: int,
    date: dt.date,
    party_size: int = 1,
):
    restaurant = db.query(Restaurant).filter(Restaurant.id == restaurant_id).first()
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")

    open_h, open_m = map(int, restaurant.opening_time.split(":"))
    close_h, close_m = map(int, restaurant.closing_time.split(":"))

    suitable_tables = (
        db.query(Table)
        .filter(Table.restaurant_id == restaurant_id, Table.capacity >= party_size)
        .all()
    )
    table_ids = [t.id for t in suitable_tables]

    if not table_ids:
        return []

    confirmed_reservations = (
        db.query(Reservation)
        .filter(
            Reservation.table_id.in_(table_ids),
            Reservation.date == date,
            Reservation.status == "confirmed",
        )
        .all()
    )

    slots = []
    hour = open_h
    while hour < close_h:
        slot_start = dt.datetime.combine(date, dt.time(hour, 0))
        slot_end = dt.datetime.combine(date, dt.time(hour + 1, 0))

        busy_table_ids = set()
        for r in confirmed_reservations:
            if r.start_time < slot_end and r.end_time > slot_start:
                busy_table_ids.add(r.table_id)

        available = len(table_ids) - len(busy_table_ids.intersection(table_ids))
        slots.append({"time": f"{hour:02d}:00", "available_tables": available})
        hour += 1

    return slots


# ── Review Services ───────────────────────────────────

def create_review(db: Session, data: ReviewCreate, user_id: int):
    existing = db.query(Review).filter(
        Review.restaurant_id == data.restaurant_id,
        Review.user_id == user_id,
    ).first()
    if existing:
        raise HTTPException(status_code=409, detail="You have already reviewed this restaurant")

    restaurant = db.query(Restaurant).filter(Restaurant.id == data.restaurant_id).first()
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")

    review = Review(
        restaurant_id=data.restaurant_id,
        user_id=user_id,
        rating=data.rating,
        comment=data.comment,
    )
    db.add(review)
    db.flush()

    avg_rating = db.query(func.avg(Review.rating)).filter(
        Review.restaurant_id == data.restaurant_id
    ).scalar()
    count = db.query(func.count(Review.id)).filter(
        Review.restaurant_id == data.restaurant_id
    ).scalar()

    restaurant.rating = round(float(avg_rating), 1)
    restaurant.rating_count = count

    db.commit()
    db.refresh(review)
    return review


def get_reviews(db: Session, restaurant_id: int, limit: int = 20, offset: int = 0):
    query = db.query(Review).filter(Review.restaurant_id == restaurant_id)
    total = query.count()
    reviews = (
        query.options(joinedload(Review.user))
        .order_by(Review.created_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )
    return reviews, total


# ── Booking Services ──────────────────────────────────

def auto_book(
    db: Session,
    restaurant_id: int,
    date: dt.date,
    start_time: dt.datetime,
    end_time: dt.datetime,
    party_size: int,
    user_id: int,
    guest_name: str,
    guest_email: str,
):
    conflicting = (
        db.query(Reservation.table_id)
        .filter(
            Reservation.status == "confirmed",
            Reservation.date == date,
            Reservation.start_time < end_time,
            Reservation.end_time > start_time,
        )
        .subquery()
    )

    table = (
        db.query(Table)
        .filter(
            Table.restaurant_id == restaurant_id,
            Table.capacity >= party_size,
            Table.id.notin_(db.query(conflicting.c.table_id)),
        )
        .order_by(Table.capacity.asc())
        .first()
    )

    if not table:
        raise HTTPException(status_code=409, detail="No tables available for this time slot and party size")

    reservation = Reservation(
        table_id=table.id,
        user_id=user_id,
        guest_name=guest_name,
        guest_email=guest_email,
        date=date,
        start_time=start_time,
        end_time=end_time,
    )
    db.add(reservation)
    db.commit()
    db.refresh(reservation)

    send_confirmation_email(
        guest_name=guest_name,
        guest_email=guest_email,
        date=str(date),
        start_time=start_time.strftime("%H:%M"),
        end_time=end_time.strftime("%H:%M"),
        table_label=table.label,
    )

    return reservation


# ── Legacy Table Services (kept for compatibility) ────

def get_available_tables(
    db: Session,
    restaurant_id: int,
    start_time: dt.datetime,
    end_time: dt.datetime,
    party_size: int | None = None,
):
    conflicting = (
        db.query(Reservation.table_id)
        .filter(
            Reservation.status == "confirmed",
            Reservation.start_time < end_time,
            Reservation.end_time > start_time,
        )
        .subquery()
    )

    query = db.query(Table).filter(
        Table.restaurant_id == restaurant_id,
        Table.id.notin_(db.query(conflicting.c.table_id)),
    )

    if party_size:
        query = query.filter(Table.capacity >= party_size)

    return query.order_by(Table.capacity.asc()).all()


def book_reservation(db: Session, data: ReservationCreate, user_id: int | None = None):
    conflict = db.query(Reservation).filter(
        Reservation.table_id == data.table_id,
        Reservation.status == "confirmed",
        Reservation.start_time < data.end_time,
        Reservation.end_time > data.start_time,
    ).first()

    if conflict:
        raise HTTPException(status_code=409, detail="Table is already reserved for this time slot")

    reservation = Reservation(
        table_id=data.table_id,
        user_id=user_id,
        guest_name=data.guest_name,
        guest_email=data.guest_email,
        date=data.date,
        start_time=data.start_time,
        end_time=data.end_time,
    )
    db.add(reservation)
    db.commit()
    db.refresh(reservation)

    table = db.query(Table).filter(Table.id == data.table_id).first()
    send_confirmation_email(
        guest_name=reservation.guest_name,
        guest_email=reservation.guest_email,
        date=str(reservation.date),
        start_time=reservation.start_time.strftime("%H:%M"),
        end_time=reservation.end_time.strftime("%H:%M"),
        table_label=table.label if table else "N/A",
    )

    return reservation


def update_reservation(db: Session, reservation_id: int, data: ReservationUpdate):
    reservation = db.query(Reservation).filter(
        Reservation.id == reservation_id,
        Reservation.status == "confirmed",
    ).first()

    if not reservation:
        raise HTTPException(status_code=404, detail="Reservation not found or already cancelled")

    update_data = data.model_dump(exclude_unset=True)
    new_table_id = update_data.get("table_id", reservation.table_id)
    new_start = update_data.get("start_time", reservation.start_time)
    new_end = update_data.get("end_time", reservation.end_time)

    if "table_id" in update_data or "start_time" in update_data or "end_time" in update_data:
        conflict = db.query(Reservation).filter(
            Reservation.table_id == new_table_id,
            Reservation.status == "confirmed",
            Reservation.start_time < new_end,
            Reservation.end_time > new_start,
            Reservation.id != reservation_id,
        ).first()

        if conflict:
            raise HTTPException(status_code=409, detail="Table is already reserved for this time slot")

    for key, value in update_data.items():
        setattr(reservation, key, value)

    db.commit()
    db.refresh(reservation)
    return reservation


def cancel_reservation(db: Session, reservation_id: int):
    reservation = db.query(Reservation).filter(
        Reservation.id == reservation_id,
        Reservation.status == "confirmed",
    ).first()

    if not reservation:
        raise HTTPException(status_code=404, detail="Reservation not found or already cancelled")

    reservation.status = "cancelled"
    db.commit()
    db.refresh(reservation)

    table = db.query(Table).filter(Table.id == reservation.table_id).first()
    send_cancellation_email(
        guest_name=reservation.guest_name,
        guest_email=reservation.guest_email,
        date=str(reservation.date),
        table_label=table.label if table else "N/A",
    )

    return reservation
