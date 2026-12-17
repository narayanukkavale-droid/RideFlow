"""Lightweight streaming aggregation: counts ride requests per pickup area in
tumbling windows and publishes results to the `ride-analytics` topic."""
import json
import os
import time
from collections import Counter
from datetime import datetime, timezone

from kafka import KafkaConsumer
from kafka.errors import NoBrokersAvailable

from .kafka_client import publish_event

BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
WINDOW_SECONDS = int(os.getenv("WINDOW_SECONDS", "10"))


def create_consumer():
    for _ in range(30):
        try:
            return KafkaConsumer(
                "ride-requests",
                bootstrap_servers=BOOTSTRAP,
                auto_offset_reset="latest",
                group_id="rideflow-stream-processor",
                value_deserializer=lambda v: json.loads(v.decode("utf-8")),
                consumer_timeout_ms=1000,
            )
        except NoBrokersAvailable:
            print("Waiting for Kafka...")
            time.sleep(3)
    raise RuntimeError("Unable to connect to Kafka")


def elapsed(start):
    return (datetime.now(timezone.utc) - start).total_seconds()


def main():
    consumer = create_consumer()
    print("RideFlow stream processor started")
    counts, start = Counter(), datetime.now(timezone.utc)
    while True:
        for message in consumer:
            counts[message.value["area"]] += 1
            if elapsed(start) >= WINDOW_SECONDS:
                break
        if elapsed(start) >= WINDOW_SECONDS:
            for area, n in counts.items():
                publish_event("ride-analytics",
                              {"area": area, "request_count": n, "window_start": start.isoformat()}, area)
                print(f"Window {start:%H:%M:%S} {area}: {n}")
            counts, start = Counter(), datetime.now(timezone.utc)


if __name__ == "__main__":
    main()
