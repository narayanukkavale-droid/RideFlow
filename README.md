# RideFlow

Real-time ride booking & fleet monitoring: FastAPI + PostgreSQL + Kafka + Streamlit.

## Run everything (one command)

    docker compose up --build

- Dashboard: http://localhost:8501
- Optional Apache Flink dashboard: http://localhost:8081 (only with `docker compose --profile flink up --build`; slower first build; if used, stop `stream-processor` to avoid double counting)
- API docs:  http://localhost:8000/docs

Simulators start automatically (drivers register, passengers book rides, rides complete).
Flow: API -> Kafka `ride-requests` -> Apache Flink job (10s windowed counts per area) -> `ride-analytics` -> analytics-consumer -> PostgreSQL -> dashboard.

Stop: `docker compose down` (add `-v` to wipe data).
