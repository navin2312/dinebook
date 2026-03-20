from datetime import datetime, date
from pydantic import BaseModel, model_validator


class ReservationCreate(BaseModel):
    table_id: int
    guest_name: str
    guest_email: str
    date: date
    start_time: datetime
    end_time: datetime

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
    date: date
    start_time: datetime
    end_time: datetime
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


class TableResponse(BaseModel):
    id: int
    label: str
    capacity: int

    model_config = {"from_attributes": True}
