import json
import os
import time

from kafka import KafkaProducer
from kafka.errors import NoBrokersAvailable

KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")

producer = None


def get_producer(retries: int = 10):
    global producer
    if producer is not None:
        return producer

    for _ in range(retries):
        try:
            producer = KafkaProducer(
                bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
                value_serializer=lambda v: json.dumps(v, default=str).encode("utf-8"),
                key_serializer=lambda k: str(k).encode("utf-8"),
                acks="all",
            )
            return producer
        except NoBrokersAvailable:
            print("Waiting for Kafka...")
            time.sleep(3)
    raise RuntimeError("Kafka is not available")


def publish_event(topic, event, key):
    """Publish to Kafka. Never raises: booking must work even if Kafka is down."""
    global producer
    try:
        p = get_producer(retries=2)
        p.send(topic, key=key, value=event)
        p.flush(timeout=10)
        return True
    except Exception as error:
        print(f"Kafka publish failed ({topic}): {error}")
        producer = None
        return False
