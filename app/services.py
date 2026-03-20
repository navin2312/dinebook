from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import and_
from fastapi import HTTPException
from app.models import Table, Reservation
from app.schemas import ReservationCreate


def get_available_tables(
    db: Session,
    restaurant_id: int,
    start_time: datetime,
    end_time: datetime,
    party_size: int | None = None,
):
    # Get IDs of tables with conflicting reservations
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


def book_reservation(db: Session, data: ReservationCreate):
    # Check for conflicts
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
        guest_name=data.guest_name,
        guest_email=data.guest_email,
        date=data.date,
        start_time=data.start_time,
        end_time=data.end_time,
    )
    db.add(reservation)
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
    return reservation
