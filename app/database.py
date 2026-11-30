"""Database connection: engine, session factory and the Base class for models."""
import os

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# The URL comes from an environment variable, so the same code
# works in Docker, locally and in tests.
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg2://lims:lims@localhost:5432/lims",
)

# SQLite (used in tests) needs this flag because FastAPI runs requests in threads.
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(bind=engine, autoflush=False)


class Base(DeclarativeBase):
    """All models inherit from this class."""


def get_db():
    """FastAPI dependency: gives a DB session to an endpoint and closes it after."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
