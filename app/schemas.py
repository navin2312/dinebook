import datetime as dt
from typing import Optional
from pydantic import BaseModel, model_validator, field_validator


# ── Auth ──────────────────────────────────────────────

class UserRegister(BaseModel):
    email: str
    password: str
    full_name: str


class UserResponse(BaseModel):
    id: int
    email: str
    full_name: str
    is_admin: bool
    created_at: dt.datetime
    model_config = {"from_attributes": True}


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ── Restaurant ────────────────────────────────────────

class RestaurantCard(BaseModel):
    id: int
    name: str
    cuisine: str
    description: Optional[str] = None
    address: str
    city: str
    image_url: Optional[str] = None
    rating: float
    rating_count: int
    price_range: int
    discount_percent: int
    opening_time: str
    closing_time: str
    model_config = {"from_attributes": True}


class TableResponse(BaseModel):
    id: int
    label: str
    capacity: int
    model_config = {"from_attributes": True}


class PhotoResponse(BaseModel):
    id: int
    image_url: str
    caption: Optional[str] = None
    model_config = {"from_attributes": True}


class RestaurantDetail(RestaurantCard):
    tables: list[TableResponse] = []
    photos: list[PhotoResponse] = []


# ── Review ────────────────────────────────────────────

class ReviewCreate(BaseModel):
    restaurant_id: int
    rating: int
    comment: Optional[str] = None

    @field_validator("rating")
    @classmethod
    def validate_rating(cls, v):
        if v < 1 or v > 5:
            raise ValueError("Rating must be between 1 and 5")
        return v


class ReviewResponse(BaseModel):
    id: int
    restaurant_id: int
    user_id: int
    user_name: str
    rating: int
    comment: Optional[str] = None
    created_at: dt.datetime
    model_config = {"from_attributes": True}


# ── Reservation ───────────────────────────────────────

class ReservationCreate(BaseModel):
    table_id: int
    guest_name: str
    guest_email: str
    date: dt.date
    start_time: dt.datetime
    end_time: dt.datetime

    @model_validator(mode="after")
    def validate_times(self):
        if self.end_time <= self.start_time:
            raise ValueError("end_time must be after start_time")
        return self


class ReservationResponse(BaseModel):
    id: int
    table_id: int
    guest_name: str
    guest_email: str
    date: dt.date
    start_time: dt.datetime
    end_time: dt.datetime
    status: str
    created_at: dt.datetime
    model_config = {"from_attributes": True}


class ReservationWithRestaurant(ReservationResponse):
    table_label: str = ""
    restaurant_name: str = ""
    restaurant_image_url: Optional[str] = None
    restaurant_id: int = 0


class ReservationUpdate(BaseModel):
    table_id: Optional[int] = None
    guest_name: Optional[str] = None
    guest_email: Optional[str] = None
    date: Optional[dt.date] = None
    start_time: Optional[dt.datetime] = None
    end_time: Optional[dt.datetime] = None

    @model_validator(mode="after")
    def validate_times(self):
        if self.start_time and self.end_time and self.end_time <= self.start_time:
            raise ValueError("end_time must be after start_time")
        return self


class BookRequest(BaseModel):
    date: dt.date
    time_slot: str  # "18:00"
    party_size: int
    guest_name: str
    guest_email: str


class SlotInfo(BaseModel):
    time: str
    available_tables: int
