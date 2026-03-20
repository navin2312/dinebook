import os
from datetime import datetime
from fastapi import FastAPI, Depends, Query, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User, Reservation
from app.schemas import (
    ReservationCreate, ReservationUpdate, ReservationResponse,
    TableResponse, UserRegister, UserResponse, TokenResponse,
)
from app.services import get_available_tables, book_reservation, update_reservation, cancel_reservation
from app.auth import hash_password, verify_password, create_access_token, get_current_user

app = FastAPI(title="Restaurant Table Reservation System")

STATIC_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/")
def index():
    return FileResponse(os.path.join(STATIC_DIR, "index.html"))


# ── Auth ──────────────────────────────────────────────

@app.post("/auth/register", response_model=UserResponse, status_code=201)
def register(data: UserRegister, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == data.email).first():
        raise HTTPException(status_code=409, detail="Email already registered")
    user = User(
        email=data.email,
        hashed_password=hash_password(data.password),
        full_name=data.full_name,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@app.post("/auth/login", response_model=TokenResponse)
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == form.username).first()
    if not user or not verify_password(form.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    token = create_access_token({"sub": user.id})
    return {"access_token": token, "token_type": "bearer"}


@app.get("/auth/me", response_model=UserResponse)
def me(current_user: User = Depends(get_current_user)):
    return current_user


# ── Health ────────────────────────────────────────────

@app.get("/health")
def health():
    return {"status": "ok"}


# ── Tables ────────────────────────────────────────────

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


# ── Reservations ──────────────────────────────────────

@app.get("/reservations/my", response_model=dict)
def my_reservations(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    reservations = (
        db.query(Reservation)
        .filter(Reservation.user_id == current_user.id)
        .order_by(Reservation.created_at.desc())
        .all()
    )
    return {"reservations": [ReservationResponse.model_validate(r) for r in reservations]}


@app.post("/reservations", response_model=dict, status_code=201)
def create_reservation(
    data: ReservationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    reservation = book_reservation(db, data, current_user.id)
    return {"reservation": ReservationResponse.model_validate(reservation)}


@app.patch("/reservations/{reservation_id}", response_model=dict)
def modify_reservation(
    reservation_id: int,
    data: ReservationUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    reservation = update_reservation(db, reservation_id, data)
    return {"reservation": ReservationResponse.model_validate(reservation)}


@app.delete("/reservations/{reservation_id}", response_model=dict)
def delete_reservation(
    reservation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    reservation = cancel_reservation(db, reservation_id)
    return {"message": "Reservation cancelled", "reservation": ReservationResponse.model_validate(reservation)}
