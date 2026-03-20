import datetime as dt
from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.models import Table, Reservation
from app.schemas import ReservationCreate, ReservationUpdate
from app.email import send_confirmation_email, send_cancellation_email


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
        party_size=party_size,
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
