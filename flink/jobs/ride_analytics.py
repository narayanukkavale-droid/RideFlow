"""Flink job: ride requests per pickup area in 10-second tumbling windows.

Kafka topic `ride-requests`  ->  Flink SQL  ->  Kafka topic `ride-analytics`
"""
import os

from pyflink.table import EnvironmentSettings, TableEnvironment

BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "kafka:9092")
WINDOW_SECONDS = int(os.getenv("WINDOW_SECONDS", "10"))

env = TableEnvironment.create(EnvironmentSettings.in_streaming_mode())
env.get_config().set("parallelism.default", "1")

env.execute_sql(f"""
    CREATE TABLE ride_requests (
        ride_id STRING,
        passenger_name STRING,
        area STRING,
        drop_area STRING,
        driver_name STRING,
        status STRING,
        ts AS PROCTIME()
    ) WITH (
        'connector' = 'kafka',
        'topic' = 'ride-requests',
        'properties.bootstrap.servers' = '{BOOTSTRAP}',
        'properties.group.id' = 'rideflow-flink',
        'scan.startup.mode' = 'latest-offset',
        'format' = 'json',
        'json.ignore-parse-errors' = 'true'
    )
""")

env.execute_sql(f"""
    CREATE TABLE ride_analytics (
        area STRING,
        request_count INT,
        window_start TIMESTAMP(3)
    ) WITH (
        'connector' = 'kafka',
        'topic' = 'ride-analytics',
        'properties.bootstrap.servers' = '{BOOTSTRAP}',
        'format' = 'json',
        'json.timestamp-format.standard' = 'ISO-8601'
    )
""")

env.execute_sql(f"""
    INSERT INTO ride_analytics
    SELECT area, CAST(COUNT(*) AS INT) AS request_count, window_start
    FROM TABLE(
        TUMBLE(TABLE ride_requests, DESCRIPTOR(ts), INTERVAL '{WINDOW_SECONDS}' SECOND)
    )
    GROUP BY window_start, window_end, area
""")
