import os
import time

from sqlalchemy import create_engine, text
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./rideflow.db")

_kwargs = {"connect_args": {"check_same_thread": False}} if DATABASE_URL.startswith("sqlite") else {"pool_pre_ping": True}
engine = create_engine(DATABASE_URL, **_kwargs)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()


def init_db(retries: int = 30, delay: float = 2.0):
    """Create tables, waiting for the database to accept connections."""
    from . import models  # noqa: F401  (register models)

    for attempt in range(retries):
        try:
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            Base.metadata.create_all(bind=engine)
            return
        except Exception as error:
            print(f"Waiting for database ({attempt + 1}/{retries}): {error}")
            time.sleep(delay)
    raise RuntimeError("Database is not available")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
