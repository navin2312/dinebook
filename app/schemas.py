import datetime as dt
from typing import Optional
from pydantic import BaseModel, model_validator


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


class TableResponse(BaseModel):
    id: int
    label: str
    capacity: int

    model_config = {"from_attributes": True}
