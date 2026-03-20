from __future__ import annotations

from collections.abc import Generator
from typing import Optional

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from app.db.settings import DATABASE_URL


def create_sessionmaker(database_url: str = DATABASE_URL) -> sessionmaker[Session]:
    connect_args: dict[str, object] = {}
    if database_url.startswith("sqlite:"):
        # SQLite needs this for usage across threads (e.g. FastAPI TestClient).
        connect_args = {"check_same_thread": False}

    engine: Engine = create_engine(
        database_url,
        pool_pre_ping=True,
        future=True,
        connect_args=connect_args,
    )
    return sessionmaker(bind=engine, autocommit=False, autoflush=False, future=True, class_=Session)


SessionLocal = create_sessionmaker(DATABASE_URL)


def get_db() -> Generator[Session, None, None]:
    """FastAPI dependency that provides a SQLAlchemy session per request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_engine(database_url: str = DATABASE_URL) -> Engine:
    # Helper for Alembic and tests.
    connect_args: dict[str, object] = {}
    if database_url.startswith("sqlite:"):
        connect_args = {"check_same_thread": False}
    return create_engine(database_url, pool_pre_ping=True, future=True, connect_args=connect_args)

