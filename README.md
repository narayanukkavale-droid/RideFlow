# 🚕 RideFlow

**Real-time ride booking and fleet monitoring system** built with FastAPI, PostgreSQL, Apache Kafka, Apache Flink and Streamlit. The whole stack starts with a single command.

Passengers book rides, the nearest available driver is assigned automatically, and a live dashboard shows ride requests per area as they happen.

---

## Features

- Passenger and driver registration
- Automatic **nearest-driver matching** using the Haversine distance formula
- Full ride lifecycle: `PENDING → ASSIGNED → STARTED → COMPLETED / CANCELLED`
- Drivers become `BUSY` when assigned and `AVAILABLE` again when the ride ends
- **Event streaming** with Kafka (booking never fails even if Kafka is down)
- **Windowed analytics**: ride requests per pickup area in 10-second tumbling windows
- Live **Streamlit dashboard** (metrics, area chart, driver map, recent rides)
- Built-in **driver and passenger simulators** that generate traffic automatically
- Optional **Apache Flink** job and dashboard

---

## Architecture

```
 Simulators ──► FastAPI ──────────────► PostgreSQL
                  │                      (passengers, drivers, rides)
                  ▼
        Kafka  topic: ride-requests
                  │
                  ▼
     Stream processor  (or Apache Flink)
        10s window, count per area
                  │
                  ▼
        Kafka  topic: ride-analytics
                  │
                  ▼
        Analytics consumer ──► PostgreSQL (area_metrics)
                                     │
                        FastAPI /analytics ──► Streamlit dashboard
```

## Tech stack

| Layer | Technology | Why |
|---|---|---|
| API | FastAPI + Uvicorn | Fast, automatic `/docs` page, built-in validation |
| Database | PostgreSQL 16 + SQLAlchemy | Reliable storage, Python classes instead of raw SQL |
| Validation | Pydantic | Checks request data (phone length, allowed statuses) |
| Messaging | Apache Kafka (`kafka-python`) | Decouples booking from analytics |
| Stream processing | Python processor (default) or Apache Flink (optional) | Real-time windowed counts |
| Dashboard | Streamlit + pandas | Live UI in pure Python |
| Packaging | Docker Compose | One command runs everything |

---

## Quick start

**Requirements:** Docker Desktop (running) and an internet connection for the first build.

```bash
git clone https://github.com/narayanukkavale-droid/RideFlow.git
cd RideFlow
docker compose up --build
```

Then open:

| Service | URL |
|---|---|
| Streamlit dashboard | http://localhost:8501 |
| API documentation (Swagger) | http://localhost:8000/docs |
| Health check | http://localhost:8000/health |
| Apache Flink dashboard (optional) | http://localhost:8081 |

The simulators start on their own: drivers register and move, passengers book rides, and rides complete. Within 10–20 seconds the area chart on the dashboard starts filling.

### Optional: run with Apache Flink

The default build uses a lightweight Python stream processor so it starts quickly. To use real Apache Flink instead (the first build is slower):

```bash
docker compose --profile flink up --build
docker compose stop stream-processor   # avoid counting every request twice
```

Open http://localhost:8081 and check **Running Jobs**.

### Stop

```bash
docker compose down        # stop, keep data
docker compose down -v     # stop and delete all data
```

---

## API overview

| Method | Endpoint | Description |
|---|---|---|
| POST | `/passengers/` | Register a passenger |
| GET | `/passengers/` | List passengers |
| GET | `/passengers/{id}` | Get one passenger |
| POST | `/drivers/` | Register a driver |
| GET | `/drivers/` | List drivers |
| PATCH | `/drivers/{id}/location` | Update driver location |
| PATCH | `/drivers/{id}/status` | Set `AVAILABLE`, `BUSY` or `OFFLINE` |
| POST | `/rides/book` | Book a ride (assigns nearest driver) |
| GET | `/rides/` | List rides, newest first |
| GET | `/rides/{ride_id}` | Get one ride |
| PATCH | `/rides/{ride_id}/status` | Update ride status |
| GET | `/analytics/areas` | Recent per-area request counts |
| GET | `/analytics/summary` | Ride and driver counts by status |

Example booking:

```bash
curl -X POST http://localhost:8000/rides/book \
  -H "Content-Type: application/json" \
  -d '{"passenger_name":"Akash","pickup_area":"Baner",
       "pickup_latitude":18.55,"pickup_longitude":73.80,"drop_area":"Wakad"}'
```

---

## Viewing the database

```bash
docker exec -it rideflow-postgres psql -U rideflow -d rideflow
```

```sql
\dt
SELECT * FROM rides ORDER BY id DESC LIMIT 10;
SELECT * FROM area_metrics ORDER BY id DESC LIMIT 10;
```

Or connect a GUI tool (DBeaver, pgAdmin) with host `localhost`, port `5433`, database `rideflow`, user `rideflow`, password `rideflow123`.

Tables: `passengers`, `drivers`, `rides`, `area_metrics`.

---

## Project structure

```
RideFlow/
├── backend/
│   └── app/
│       ├── main.py                 # FastAPI entry point
│       ├── database.py             # DB connection and startup retry
│       ├── models.py               # SQLAlchemy tables
│       ├── schemas.py              # Pydantic request/response models
│       ├── kafka_client.py         # Kafka producer
│       ├── stream_processor.py     # Default windowed counting
│       ├── analytics_consumer.py   # Saves analytics to PostgreSQL
│       ├── routes/                 # passenger, driver, rides, analytics
│       └── services/               # driver_matching, ride_service
├── flink/                          # Optional Apache Flink job
├── dashboard/                      # Streamlit app
├── simulator/                      # Driver and passenger simulators
└── docker-compose.yml
```

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `port is already allocated` | An old copy is running. Run `docker compose down`, or stop whatever uses ports 8000, 8501, 5433. |
| `No such image: postgres:16` | Run `docker pull postgres:16`, then start again. |
| Area chart says "Waiting for analytics events" | Wait about 20 seconds. Still empty: `docker compose logs stream-processor analytics-consumer` |
| Flink job not listed | `docker compose logs flink-job` |
| Docker not running | Start Docker Desktop and wait until it says Running. |

---

## Ride status flow

```
PENDING ──(driver found)──► ASSIGNED ──► STARTED ──► COMPLETED
                                │
                                └──────────────────► CANCELLED
```

## License

Free to use for learning and portfolio projects.
