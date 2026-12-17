import json
import os
import time
from datetime import datetime

from kafka import KafkaConsumer
from kafka.errors import NoBrokersAvailable
from sqlalchemy.orm import Session

from .database import SessionLocal, init_db
from .models import AreaMetric


KAFKA_BOOTSTRAP_SERVERS = os.getenv(
    "KAFKA_BOOTSTRAP_SERVERS",
    "localhost:9092"
)


def create_consumer():

    for attempt in range(10):
        try:
            return KafkaConsumer(
                "ride-analytics",
                bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
                auto_offset_reset="latest",
                enable_auto_commit=True,
                value_deserializer=lambda value: json.loads(
                    value.decode("utf-8")
                ),
                group_id="rideflow-analytics-group"
            )

        except NoBrokersAvailable:
            print("Waiting for Kafka...")
            time.sleep(3)

    raise RuntimeError("Unable to connect to Kafka")


def save_metrics(db: Session, event):

    metric = AreaMetric(
        area=event["area"],
        request_count=event["request_count"],
        window_start=datetime.fromisoformat(event["window_start"]) if event.get("window_start") else None
    )

    db.add(metric)
    db.commit()


def main():

    init_db()

    consumer = create_consumer()

    print("RideFlow analytics consumer started")

    for message in consumer:

        db = SessionLocal()

        try:
            event = message.value

            print("Received analytics:", event)

            save_metrics(db, event)

        except Exception as error:
            db.rollback()

            print("Analytics processing error:", error)

        finally:
            db.close()

if __name__ == "__main__":
    main()