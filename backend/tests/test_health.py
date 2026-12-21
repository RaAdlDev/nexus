from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

from app import database
from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_ready_when_database_answers(monkeypatch):
    monkeypatch.setattr(database, "check_database", lambda: None)
    assert client.get("/ready").status_code == 200


def test_not_ready_when_database_is_down(monkeypatch):
    def fail():
        raise OperationalError("SELECT 1", {}, Exception("secret detail"))

    monkeypatch.setattr(database, "check_database", fail)
    response = client.get("/ready")
    assert response.status_code == 503
    assert response.json() == {"detail": "Database unavailable"}
