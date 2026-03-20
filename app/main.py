from datetime import datetime
from fastapi import FastAPI, Depends, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas import ReservationCreate, ReservationResponse, TableResponse
from app.services import get_available_tables, book_reservation, cancel_reservation

app = FastAPI(title="Restaurant Table Reservation System")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/tables/available", response_model=dict)
def available_tables(
    restaurant_id: int = Query(..., alias="restaurantId"),
    start_time: datetime = Query(..., alias="startTime"),
    end_time: datetime = Query(..., alias="endTime"),
    party_size: int | None = Query(None, alias="partySize"),
    db: Session = Depends(get_db),
):
    tables = get_available_tables(db, restaurant_id, start_time, end_time, party_size)
    return {"tables": [TableResponse.model_validate(t) for t in tables]}


@app.post("/reservations", response_model=dict, status_code=201)
def create_reservation(data: ReservationCreate, db: Session = Depends(get_db)):
    reservation = book_reservation(db, data)
    return {"reservation": ReservationResponse.model_validate(reservation)}


@app.delete("/reservations/{reservation_id}", response_model=dict)
def delete_reservation(reservation_id: int, db: Session = Depends(get_db)):
    reservation = cancel_reservation(db, reservation_id)
    return {"message": "Reservation cancelled", "reservation": ReservationResponse.model_validate(reservation)}
