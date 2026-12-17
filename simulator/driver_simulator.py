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

drivers = [
    "Driver_A",
    "Driver_B",
    "Driver_C",
    "Driver_D",
    "Driver_E"
]

areas = [
    "Hinjewadi",
    "Wakad",
    "Baner",
    "Aundh",
    "Pimple Saudagar"
]


def register_driver(driver_name):
    existing = requests.get(f"{API_URL}/drivers/", timeout=10).json()
    if any(d["driver_name"] == driver_name for d in existing):
        return {"driver_name": driver_name, "id": "existing"}

    driver_data = {
        "driver_name": driver_name,
        "area": random.choice(areas),
        "latitude": 18.5204 + random.uniform(-0.04, 0.04),
        "longitude": 73.8567 + random.uniform(-0.04, 0.04)
    }

    response = requests.post(
        f"{API_URL}/drivers/",
        json=driver_data,
        timeout=10
    )

    response.raise_for_status()
    return response.json()


def update_location(driver):

    latitude = driver["latitude"] + random.uniform(-0.002, 0.002)
    longitude = driver["longitude"] + random.uniform(-0.002, 0.002)

    response = requests.patch(
        f"{API_URL}/drivers/{driver['id']}/location",
        params={
            "latitude": latitude,
            "longitude": longitude
        },
        timeout=10
    )

    response.raise_for_status()

    return latitude, longitude


def main():

    wait_for_api()
    print("=" * 50)
    print("       RIDEFLOW DRIVER SIMULATOR")
    print("=" * 50)

    for driver_name in drivers:

        try:
            result = register_driver(driver_name)

            print(
                "Registered:",
                result.get("driver_name"),
                "| ID:",
                result.get("id", result.get("driver_id"))
            )

        except requests.RequestException as error:
            print(f"Registration failed for {driver_name}: {error}")

    print("\nDriver location simulation started.")

    while True:

        try:
            response = requests.get(
                f"{API_URL}/drivers/",
                timeout=10
            )

            response.raise_for_status()
            all_drivers = response.json()

            for driver in all_drivers:

                if driver["status"] == "AVAILABLE":

                    latitude, longitude = update_location(driver)

                    print(
                        f"{driver['driver_name']} | "
                        f"Location: {latitude:.5f}, {longitude:.5f}"
                    )

                else:
                    print(
                        f"{driver['driver_name']} | "
                        f"Status: {driver['status']}"
                    )

        except requests.RequestException as error:
            print("Location update failed:", error)

        print("\nWaiting 5 seconds...")
        time.sleep(5)


if __name__ == "__main__":
    main()