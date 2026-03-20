from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session, joinedload
from app.database import get_db
from app.models import User, Table, Reservation
from app.schemas import (
    ReservationCreate, ReservationUpdate, ReservationResponse,
    ReservationWithRestaurant, TableResponse,
)
from app.services.booking_service import (
    get_available_tables, book_reservation, update_reservation, cancel_reservation,
)
from app.auth import get_current_user
import datetime as dt
from fastapi import Query

router = APIRouter(tags=["reservations"])


@router.get("/reservations/my")
def my_reservations(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    reservations = (
        db.query(Reservation)
        .options(joinedload(Reservation.table).joinedload(Table.restaurant))
        .filter(Reservation.user_id == current_user.id)
        .order_by(Reservation.created_at.desc())
        .all()
    )

    result = []
    for r in reservations:
        data = ReservationWithRestaurant(
            id=r.id,
            table_id=r.table_id,
            guest_name=r.guest_name,
            guest_email=r.guest_email,
            date=r.date,
            start_time=r.start_time,
            end_time=r.end_time,
            status=r.status,
            created_at=r.created_at,
            table_label=r.table.label if r.table else "",
            restaurant_name=r.table.restaurant.name if r.table and r.table.restaurant else "",
            restaurant_image_url=r.table.restaurant.image_url if r.table and r.table.restaurant else None,
            restaurant_id=r.table.restaurant.id if r.table and r.table.restaurant else 0,
        )
        result.append(data)

    return {"reservations": result}


@router.post("/reservations", status_code=201)
def create_reservation(
    data: ReservationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    reservation = book_reservation(db, data, current_user.id)
    return {"reservation": ReservationResponse.model_validate(reservation)}


@router.patch("/reservations/{reservation_id}")
def modify_reservation(
    reservation_id: int,
    data: ReservationUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    reservation = update_reservation(db, reservation_id, data)
    return {"reservation": ReservationResponse.model_validate(reservation)}


@router.delete("/reservations/{reservation_id}")
def delete_reservation(
    reservation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    reservation = cancel_reservation(db, reservation_id)
    return {"message": "Reservation cancelled", "reservation": ReservationResponse.model_validate(reservation)}


@router.get("/tables/available")
def available_tables(
    restaurant_id: int = Query(..., alias="restaurantId"),
    start_time: dt.datetime = Query(..., alias="startTime"),
    end_time: dt.datetime = Query(..., alias="endTime"),
    party_size: int | None = Query(None, alias="partySize"),
    db: Session = Depends(get_db),
):
    tables = get_available_tables(db, restaurant_id, start_time, end_time, party_size)
    return {"tables": [TableResponse.model_validate(t) for t in tables]}
