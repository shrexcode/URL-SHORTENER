"""
Database setup using SQLAlchemy + SQLite.

Data is persisted to a file on disk (url_shortener.db) so it survives
application restarts. We never load the whole table into memory: every
query below uses filters / pagination instead of `.all()` on a full table.
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from .config import settings

# `check_same_thread` is only needed for SQLite when used with multiple
# threads (FastAPI's default test client / dev server does this).
connect_args = {"check_same_thread": False} if "sqlite" in settings.DATABASE_URL else {}

engine = create_engine(settings.DATABASE_URL, connect_args=connect_args)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """FastAPI dependency that yields a database session per-request
    and always closes it afterwards, even if an error occurs."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
