from typing import List

from fastapi import APIRouter, Depends, HTTPException

from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Passenger
from ..schemas import PassengerCreate, PassengerOut


router = APIRouter(
    prefix="/passengers",
    tags=["Passengers"]
)


# Register a new passenger
@router.post("/")
def register_passenger(
    passenger_data: PassengerCreate,
    db: Session = Depends(get_db)
):

    existing_passenger = db.query(Passenger).filter(
        Passenger.phone == passenger_data.phone
    ).first()

    if existing_passenger:
        raise HTTPException(
            status_code=400,
            detail="Passenger phone number already registered"
        )

    passenger = Passenger(
        name=passenger_data.name,
        phone=passenger_data.phone
    )

    try:
        db.add(passenger)
        db.commit()
        db.refresh(passenger)

        return {
            "message": "Passenger registered successfully",
            "passenger_id": passenger.id,
            "name": passenger.name,
            "phone": passenger.phone
        }

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to register passenger"
        )


# Get all passengers
@router.get("/", response_model=List[PassengerOut])
def get_passengers(
    db: Session = Depends(get_db)
):

    passengers = db.query(Passenger).all()

    return passengers


# Get passenger by ID
@router.get("/{passenger_id}", response_model=PassengerOut)
def get_passenger(
    passenger_id: int,
    db: Session = Depends(get_db)
):

    passenger = db.query(Passenger).filter(
        Passenger.id == passenger_id
    ).first()

    if not passenger:
        raise HTTPException(
            status_code=404,
            detail="Passenger not found"
        )

    return passenger