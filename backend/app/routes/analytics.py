from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import AreaMetric, Driver, Ride
from ..schemas import AreaMetricOut

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/areas", response_model=List[AreaMetricOut])
def recent_area_metrics(limit: int = 200, db: Session = Depends(get_db)):
    return db.query(AreaMetric).order_by(AreaMetric.id.desc()).limit(limit).all()


@router.get("/summary")
def summary(db: Session = Depends(get_db)):
    rides = dict(db.query(Ride.status, func.count(Ride.id)).group_by(Ride.status).all())
    drivers = dict(db.query(Driver.status, func.count(Driver.id)).group_by(Driver.status).all())
    return {"rides_by_status": rides, "drivers_by_status": drivers}
