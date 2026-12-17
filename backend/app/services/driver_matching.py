import math
 
from sqlalchemy.orm import Session
 
from ..models import Driver
 
 
# Calculate distance between two geographical coordinates
def calculate_distance(lat1, lon1, lat2, lon2):
 
    earth_radius = 6371  # Distance in kilometers
 
    lat1 = math.radians(lat1)
    lon1 = math.radians(lon1)
 
    lat2 = math.radians(lat2)
    lon2 = math.radians(lon2)
 
    dlat = lat2 - lat1
    dlon = lon2 - lon1
 
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1)
        * math.cos(lat2)
        * math.sin(dlon / 2) ** 2
    )
 
    c = 2 * math.atan2(
        math.sqrt(a),
        math.sqrt(1 - a)
    )
 
    distance = earth_radius * c
 
    return distance
 
 
# Find the nearest available driver
def find_nearest_driver(
    db: Session,
    pickup_lat: float,
    pickup_lon: float
):
 
    drivers = (
        db.query(Driver)
        .filter(Driver.status == "AVAILABLE")
        .all()
    )
 
    if not drivers:
        return None
 
    nearest_driver = None
    minimum_distance = float("inf")
 
    for driver in drivers:
 
        distance = calculate_distance(
            pickup_lat,
            pickup_lon,
            driver.latitude,
            driver.longitude
        )
 
        print(
            f"{driver.driver_name}: "
            f"{distance:.2f} km"
        )
 
        if distance < minimum_distance:
 
            minimum_distance = distance
            nearest_driver = driver
 
    return nearest_driver
