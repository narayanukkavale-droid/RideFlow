import json

from pyflink.common import Types, WatermarkStrategy
from pyflink.common.serialization import SimpleStringSchema
from pyflink.datastream import StreamExecutionEnvironment

from pyflink.datastream.connectors.kafka import (
    KafkaSource,
    KafkaSink,
    KafkaOffsetsInitializer,
    KafkaRecordSerializationSchema
)


# Extract pickup area
def extract_area(event_string):

    event = json.loads(event_string)

    area = event.get("pickup_area", "UNKNOWN")

    return area, 1


# Update area-wise count
def update_count(old_value, new_value):

    return (
        old_value[0],
        old_value[1] + new_value[1]
    )


# Convert analytics into JSON
def convert_to_json(items):

    analytics = {
        "area": items[0],
        "request_count": items[1],
        "window_start": None
    }

    return json.dumps(analytics)


def main():

    # Create Flink environment
    env = StreamExecutionEnvironment.get_execution_environment()

    env.set_parallelism(1)

    # Kafka Source Configuration
    source = (
        KafkaSource.builder()
        .set_bootstrap_servers("kafka:29092")
        .set_topics("ride-requests")
        .set_group_id("rideflow-flink-group")
        .set_starting_offsets(
            KafkaOffsetsInitializer.earliest()
        )
        .set_value_only_deserializer(
            SimpleStringSchema()
        )
        .build()
    )

    # Read events from Kafka
    ride_stream = env.from_source(
        source,
        WatermarkStrategy.no_watermarks(),
        "Ride Request Source"
    )

    # Extract pickup area
    area_stream = ride_stream.map(
        extract_area,
        output_type=Types.TUPLE([
            Types.STRING(),
            Types.INT()
        ])
    )

    # Group by area
    grouped_stream = area_stream.key_by(
        lambda item: item[0]
    )

    # Calculate area-wise count
    count_stream = grouped_stream.reduce(
        update_count
    )

    # Convert results into JSON
    analytics_stream = count_stream.map(
        convert_to_json,
        output_type=Types.STRING()
    )

    # Kafka Sink Configuration
    sink = (
        KafkaSink.builder()
        .set_bootstrap_servers("kafka:29092")
        .set_record_serializer(
            KafkaRecordSerializationSchema.builder()
            .set_topic("ride-analytics")
            .set_value_serialization_schema(
                SimpleStringSchema()
            )
            .build()
        )
        .build()
    )

    # Publish analytics to Kafka
    analytics_stream.sink_to(sink)

    # Execute Flink Job
    env.execute("RideFlow Real-Time Analytics")


if __name__ == "__main__":
    main()

