"""
Tests for simulation-history persistence (service + endpoints).

Uses an isolated temporary SQLite database via a dependency override, so no
external database is required.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.db.database import Base, get_db
from app.services.history import (
    save_simulation,
    list_simulations,
    get_simulation,
    delete_simulation,
)

pytestmark = pytest.mark.db


@pytest.fixture
def db_session(tmp_path):
    """A SQLAlchemy session bound to a throwaway SQLite file."""
    url = f"sqlite:///{tmp_path.as_posix()}/history.db"
    engine = create_engine(url, connect_args={"check_same_thread": False}, future=True)
    Base.metadata.create_all(bind=engine)
    TestingSession = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
    session = TestingSession()
    try:
        yield session
    finally:
        session.close()
        engine.dispose()


@pytest.fixture
def client(tmp_path):
    """TestClient with get_db overridden to a temporary SQLite database."""
    url = f"sqlite:///{tmp_path.as_posix()}/history_api.db"
    engine = create_engine(url, connect_args={"check_same_thread": False}, future=True)
    Base.metadata.create_all(bind=engine)
    TestingSession = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)

    def override_get_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()
    engine.dispose()


SAMPLE_PARAMS = {"dose": 1000, "route": "IV", "vd": 50, "cl": 5}
SAMPLE_RESULTS = {"cmax": 20.0, "auc": 198.4, "half_life": 6.93, "time": [0, 1, 2]}


class TestHistoryService:
    def test_save_and_get(self, db_session):
        rec = save_simulation(
            db_session, SAMPLE_PARAMS, SAMPLE_RESULTS, label="Test", drug_name="vancomycin"
        )
        assert rec.id is not None
        fetched = get_simulation(db_session, rec.id)
        assert fetched.label == "Test"
        assert fetched.cmax == 20.0
        assert fetched.parameters["dose"] == 1000

    def test_list_newest_first(self, db_session):
        first = save_simulation(db_session, SAMPLE_PARAMS, SAMPLE_RESULTS, label="A")
        second = save_simulation(db_session, SAMPLE_PARAMS, SAMPLE_RESULTS, label="B")
        records = list_simulations(db_session)
        assert len(records) == 2
        assert records[0].id == second.id  # newest first

    def test_delete(self, db_session):
        rec = save_simulation(db_session, SAMPLE_PARAMS, SAMPLE_RESULTS)
        assert delete_simulation(db_session, rec.id) is True
        assert get_simulation(db_session, rec.id) is None
        assert delete_simulation(db_session, rec.id) is False  # already gone


class TestHistoryEndpoints:
    def test_save_endpoint(self, client):
        resp = client.post(
            "/api/history",
            json={
                "label": "My run",
                "drug_name": "vancomycin",
                "parameters": SAMPLE_PARAMS,
                "results": SAMPLE_RESULTS,
            },
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["id"] >= 1
        assert data["label"] == "My run"
        assert data["results"]["cmax"] == 20.0

    def test_list_endpoint(self, client):
        for i in range(3):
            client.post(
                "/api/history",
                json={"label": f"run-{i}", "parameters": SAMPLE_PARAMS, "results": SAMPLE_RESULTS},
            )
        resp = client.get("/api/history")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) == 3
        # Summary view should not carry the heavy arrays.
        assert "results" not in data[0]

    def test_get_and_delete_endpoint(self, client):
        created = client.post(
            "/api/history",
            json={"parameters": SAMPLE_PARAMS, "results": SAMPLE_RESULTS},
        ).json()
        rid = created["id"]

        got = client.get(f"/api/history/{rid}")
        assert got.status_code == 200
        assert got.json()["parameters"]["dose"] == 1000

        deleted = client.delete(f"/api/history/{rid}")
        assert deleted.status_code == 204

        assert client.get(f"/api/history/{rid}").status_code == 404

    def test_get_missing_returns_404(self, client):
        assert client.get("/api/history/99999").status_code == 404

    def test_pagination(self, client):
        for i in range(5):
            client.post(
                "/api/history",
                json={"label": f"r{i}", "parameters": SAMPLE_PARAMS, "results": SAMPLE_RESULTS},
            )
        resp = client.get("/api/history", params={"limit": 2, "offset": 0})
        assert len(resp.json()) == 2


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
