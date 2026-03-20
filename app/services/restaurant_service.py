import datetime as dt
from sqlalchemy.orm import Session, joinedload
from fastapi import HTTPException
from app.models import Restaurant, Table, Reservation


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
        .options(joinedload(Restaurant.tables), joinedload(Restaurant.photos))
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
