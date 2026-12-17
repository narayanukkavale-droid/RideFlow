from sqlalchemy import (
    Column,
    Integer,
    Float,
    String,
    DateTime,
    ForeignKey,
    func
)

from .database import Base


# Passenger Model
class Passenger(Base):

    __tablename__ = "passengers"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String(100), nullable=False)

    phone = Column(String(20), unique=True, nullable=False)


# Driver Model
class Driver(Base):

    __tablename__ = "drivers"

    id = Column(Integer, primary_key=True, index=True)

    driver_name = Column(String(100), nullable=False)

    area = Column(String(100), nullable=False)

    latitude = Column(Float, nullable=False)

    longitude = Column(Float, nullable=False)

    status = Column(String(30), default="AVAILABLE")


# Ride Model
class Ride(Base):

    __tablename__ = "rides"

    id = Column(Integer, primary_key=True, index=True)

    ride_id = Column(String(50), unique=True, index=True, nullable=False)

    passenger_name = Column(String(100), nullable=False)

    pickup_area = Column(String(100), nullable=False)

    pickup_latitude = Column(Float, nullable=False)

    pickup_longitude = Column(Float, nullable=False)

    drop_area = Column(String(100), nullable=False)

    driver_name = Column(String(100), nullable=True)

    status = Column(String(30), default="PENDING")

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )


# Area Analytics Model
class AreaMetric(Base):

    __tablename__ = "area_metrics"

    id = Column(Integer, primary_key=True, index=True)

    area = Column(String(100), nullable=False)

    request_count = Column(Integer, default=0)

    window_start = Column(DateTime(timezone=True), nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )