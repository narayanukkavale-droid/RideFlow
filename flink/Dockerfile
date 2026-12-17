FROM flink:1.19.1-java11

# Python + PyFlink (job is written with the PyFlink Table API)
RUN apt-get update && \
    apt-get install -y --no-install-recommends python3 python3-pip python3-dev && \
    ln -sf /usr/bin/python3 /usr/bin/python && \
    rm -rf /var/lib/apt/lists/*
RUN pip3 install --no-cache-dir apache-flink==1.19.1

# Kafka connector for Flink SQL
ADD https://repo1.maven.org/maven2/org/apache/flink/flink-sql-connector-kafka/3.2.0-1.19/flink-sql-connector-kafka-3.2.0-1.19.jar /opt/flink/lib/
RUN chmod 644 /opt/flink/lib/flink-sql-connector-kafka-3.2.0-1.19.jar

COPY jobs /opt/flink/jobs
