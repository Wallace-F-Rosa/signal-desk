from datetime import datetime, timezone
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

from main import app
from messages.db import get_session


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def _message_row(*, text: str = "hello", message_id: int = 1) -> dict:
    return {
        "id": message_id,
        "text": text,
        "created_at": datetime(2026, 12, 7, 12, 0, tzinfo=timezone.utc),
        "status": "sent",
    }


def _session_with_execute(result):
    session = MagicMock()
    session.execute.return_value = result
    return session


def test_health_returns_ok(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_ready_returns_ready_when_database_responds(client, monkeypatch):
    connection = MagicMock()
    connection.__enter__.return_value = connection
    connection.__exit__.return_value = None
    connection.execute.return_value = None

    engine = MagicMock()
    engine.connect.return_value = connection
    monkeypatch.setattr("main.engine", engine)

    response = client.get("/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ready"}


def test_ready_returns_503_when_database_unavailable(client, monkeypatch):
    engine = MagicMock()
    engine.connect.side_effect = OperationalError("SELECT 1", {}, Exception("down"))
    monkeypatch.setattr("main.engine", engine)

    response = client.get("/ready")

    assert response.status_code == 503
    assert response.json() == {"detail": "Database is unavailable"}


def test_create_message_returns_201(client):
    result = MagicMock()
    result.mappings.return_value.one.return_value = _message_row()
    session = _session_with_execute(result)

    def override_get_session():
        yield session

    app.dependency_overrides[get_session] = override_get_session

    response = client.post("/api/messages", json={"text": "hello"})

    assert response.status_code == 201
    body = response.json()
    assert body["id"] == 1
    assert body["text"] == "hello"
    assert body["status"] == "sent"
    assert "created_at" in body
    session.commit.assert_called_once()


def test_create_message_rejects_blank_text(client):
    response = client.post("/api/messages", json={"text": "   "})

    assert response.status_code == 422


def test_create_message_rejects_overlength_text(client):
    response = client.post("/api/messages", json={"text": "x" * 5001})

    assert response.status_code == 422


def test_create_message_returns_503_on_database_error(client):
    session = MagicMock()
    session.execute.side_effect = OperationalError("INSERT", {}, Exception("down"))

    def override_get_session():
        yield session

    app.dependency_overrides[get_session] = override_get_session

    response = client.post("/api/messages", json={"text": "hello"})

    assert response.status_code == 503
    assert response.json() == {"detail": "Unable to save message"}
    session.rollback.assert_called_once()


def test_list_messages_returns_200(client):
    result = MagicMock()
    result.mappings.return_value.all.return_value = [
        _message_row(text="one", message_id=1),
        _message_row(text="two", message_id=2),
    ]
    session = _session_with_execute(result)

    def override_get_session():
        yield session

    app.dependency_overrides[get_session] = override_get_session

    response = client.get("/api/messages")

    assert response.status_code == 200
    body = response.json()
    assert len(body) == 2
    assert body[0]["text"] == "one"
    assert body[1]["text"] == "two"


def test_list_messages_returns_503_on_database_error(client):
    session = MagicMock()
    session.execute.side_effect = OperationalError("SELECT", {}, Exception("down"))

    def override_get_session():
        yield session

    app.dependency_overrides[get_session] = override_get_session

    response = client.get("/api/messages")

    assert response.status_code == 503
    assert response.json() == {"detail": "Unable to load messages"}


def test_unknown_path_returns_404(client):
    response = client.get("/does-not-exist")

    assert response.status_code == 404
