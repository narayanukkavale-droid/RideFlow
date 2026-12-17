import uuid

from sqlalchemy.orm import Session

from ..kafka_client import publish_event
from ..models import Driver, Ride
from ..schemas import RideCreate
from .driver_matching import find_nearest_driver


def _event(ride: Ride):
    return {
        "ride_id": ride.ride_id,
        "passenger_name": ride.passenger_name,
        "area": ride.pickup_area,
        "drop_area": ride.drop_area,
        "driver_name": ride.driver_name,
        "status": ride.status,
    }


def create_ride(db: Session, data: RideCreate) -> Ride:
    ride = Ride(
        ride_id="RIDE-" + uuid.uuid4().hex[:8].upper(),
        passenger_name=data.passenger_name,
        pickup_area=data.pickup_area,
        pickup_latitude=data.pickup_latitude,
        pickup_longitude=data.pickup_longitude,
        drop_area=data.drop_area,
        status="PENDING",
    )

    driver = find_nearest_driver(db, data.pickup_latitude, data.pickup_longitude)
    if driver:
        driver.status = "BUSY"
        ride.driver_name = driver.driver_name
        ride.status = "ASSIGNED"

    db.add(ride)
    db.commit()
    db.refresh(ride)

    publish_event("ride-requests", _event(ride), ride.ride_id)
    return ride


def update_ride_status(db: Session, ride_id: str, status: str):
    ride = db.query(Ride).filter(Ride.ride_id == ride_id).first()
    if not ride:
        return None

    ride.status = status

    # Free the driver when the ride is finished
    if status in ("COMPLETED", "CANCELLED") and ride.driver_name:
        driver = db.query(Driver).filter(Driver.driver_name == ride.driver_name).first()
        if driver and driver.status == "BUSY":
            driver.status = "AVAILABLE"

    db.commit()
    db.refresh(ride)

    publish_event("ride-status", _event(ride), ride.ride_id)
    return ride
