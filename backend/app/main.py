from fastapi import FastAPI

from .database import init_db

from .routes import passenger, driver, rides, analytics


app = FastAPI(
    title="RideFlow API",
    description="Real-Time Ride Booking and Fleet Monitoring System",
    version="1.0.0"
)


# Database Startup
@app.on_event("startup")
def startup():

    init_db()

    print("RideFlow database connected successfully")


# Register API Routes
app.include_router(passenger.router)
app.include_router(driver.router)
app.include_router(rides.router)
app.include_router(analytics.router)


# Home API
@app.get("/")
def home():

    return {
        "project": "RideFlow",
        "message": "Real-Time Ride Booking API is running",
        "status": "success"
    }


# Health Check API
@app.get("/health")
def health():

    return {
        "status": "healthy"
    }