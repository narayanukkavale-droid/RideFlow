from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

RIDE_STATUSES = ("PENDING", "ASSIGNED", "STARTED", "COMPLETED", "CANCELLED")


class PassengerCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    phone: str = Field(min_length=10, max_length=20)


class PassengerOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    phone: str


class DriverCreate(BaseModel):
    driver_name: str = Field(min_length=2, max_length=100)
    area: str
    latitude: float
    longitude: float


class DriverOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    driver_name: str
    area: str
    latitude: float
    longitude: float
    status: str


class RideCreate(BaseModel):
    passenger_name: str
    pickup_area: str
    pickup_latitude: float
    pickup_longitude: float
    drop_area: str


class RideOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    ride_id: str
    passenger_name: str
    pickup_area: str
    pickup_latitude: float
    pickup_longitude: float
    drop_area: str
    driver_name: Optional[str] = None
    status: str
    created_at: Optional[datetime] = None


class RideStatusUpdate(BaseModel):
    status: str = Field(pattern="^(PENDING|ASSIGNED|STARTED|COMPLETED|CANCELLED)$")


class AreaMetricOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    area: str
    request_count: int
    window_start: Optional[datetime] = None
    created_at: Optional[datetime] = None
