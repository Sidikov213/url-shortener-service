from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.db.base import Base
from app.db.session import create_sessionmaker, get_db, get_engine
from app.main import app


@pytest.fixture()
def client(tmp_path: Path) -> Iterator[TestClient]:
    # Use a file-backed SQLite DB so each SQLAlchemy connection sees the same data.
    db_url = f"sqlite+pysqlite:///{tmp_path / 'test_links.db'}"
    engine = get_engine(db_url)
    Base.metadata.create_all(bind=engine)

    SessionLocal = create_sessionmaker(db_url)

    def override_get_db():
        db = SessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()

