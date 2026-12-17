import os
import random
import time
import requests


API_URL = os.getenv("API_URL", "http://localhost:8000")


def wait_for_api():
    while True:
        try:
            requests.get(f"{API_URL}/health", timeout=5).raise_for_status()
            return
        except requests.RequestException:
            print("Waiting for API...")
            time.sleep(3)


# Sample passenger data
passengers = [
    ("Akash", "9000000001"),
    ("Rahul", "9000000002"),
    ("Priya", "9000000003"),
    ("Sneha", "9000000004"),
    ("Amit", "9000000005"),
    ("Neha", "9000000006"),
    ("Rohit", "9000000007"),
    ("Pooja", "9000000008"),
    ("Karan", "9000000009"),
    ("Anjali", "9000000010")
]


# Sample Pune locations
areas = [
    "Hinjewadi",
    "Wakad",
    "Baner",
    "Aundh",
    "Pimple Saudagar",
    "Shivajinagar",
    "Kothrud",
    "Viman Nagar"
]


# Register Passenger
def register_passenger(name, phone):

    response = requests.post(
        f"{API_URL}/passengers/",
        json={
            "name": name,
            "phone": phone
        },
        timeout=10
    )

    if response.status_code == 400:  # already registered
        return {"name": name}

    response.raise_for_status()

    return response.json()


# Book Ride
def book_ride(name):

    pickup = random.choice(areas)

    drop = random.choice(
        [area for area in areas if area != pickup]
    )

    # Approximate coordinates around Pune
    pickup_lat = 18.5204 + random.uniform(-0.04, 0.04)
    pickup_lon = 73.8567 + random.uniform(-0.04, 0.04)

    ride_data = {
        "passenger_name": name,
        "pickup_area": pickup,
        "pickup_latitude": pickup_lat,
        "pickup_longitude": pickup_lon,
        "drop_area": drop
    }

    response = requests.post(
        f"{API_URL}/rides/book",
        json=ride_data,
        timeout=10
    )

    response.raise_for_status()

    return response.json()


def finish_ride(ride_id):
    """Move a ride through its lifecycle so drivers become available again."""
    for status in ("STARTED", "COMPLETED"):
        time.sleep(random.uniform(2, 5))
        requests.patch(
            f"{API_URL}/rides/{ride_id}/status",
            json={"status": status},
            timeout=10
        ).raise_for_status()


# Main Simulator
def main():
    wait_for_api()

    print("=" * 50)
    print("       RIDEFLOW PASSENGER SIMULATOR")
    print("=" * 50)

    for name, phone in passengers:
        try:
            register_passenger(name, phone)
        except requests.RequestException as error:
            print("Registration failed:", error)

    while True:
        name = random.choice(passengers)[0]
        try:
            ride = book_ride(name)
            print(
                f"{ride['ride_id']} | {name} | "
                f"Driver: {ride.get('driver') or 'Not assigned'} | {ride['status']}"
            )
            if ride["status"] == "ASSIGNED":
                finish_ride(ride["ride_id"])
        except requests.RequestException as error:
            print("Request failed:", error)

        time.sleep(random.uniform(1, 3))


if __name__ == "__main__":
    main()
