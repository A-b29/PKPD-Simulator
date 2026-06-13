"""
Database engine and session management.

Persistence is optional and database-agnostic via SQLAlchemy. By default it
uses a local SQLite file so the feature works out of the box with no external
services; set ``DATABASE_URL`` (e.g. a PostgreSQL URL) to use another backend.
"""

import os
import logging
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

logger = logging.getLogger(__name__)

# Default to a local SQLite file; override with DATABASE_URL for PostgreSQL etc.
DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///./pkpd_history.db")

# SQLite needs check_same_thread disabled for FastAPI's threadpool.
_connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(DATABASE_URL, connect_args=_connect_args, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
Base = declarative_base()


def get_db():
    """FastAPI dependency yielding a database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> bool:
    """
    Create tables if they do not exist.

    Returns True on success. Failures (e.g. an unreachable configured database)
    are logged and swallowed so the rest of the API still starts — the history
    endpoints will then surface a clear error per request instead.
    """
    # Import models so they are registered on the metadata before create_all.
    from app.db import models  # noqa: F401

    try:
        Base.metadata.create_all(bind=engine)
        return True
    except Exception:  # pragma: no cover - depends on external DB availability
        logger.exception("Database initialization failed; persistence disabled")
        return False
