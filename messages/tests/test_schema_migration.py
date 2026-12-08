import importlib.util
from pathlib import Path
from unittest.mock import MagicMock

from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

from main import app
from messages.db import get_session
from messages.db import session as session_module


def test_startup_does_not_define_runtime_table_bootstrap():
    assert not hasattr(session_module, "init_db")
    source = Path(__file__).resolve().parents[1] / "src" / "main.py"
    assert "init_db" not in source.read_text(encoding="utf-8")


def test_initial_migration_defines_messages_table_and_list_index():
    revision_path = (
        Path(__file__).resolve().parents[1]
        / "migrations"
        / "versions"
        / "20261207_0001_create_messages_table.py"
    )
    assert revision_path.exists()

    spec = importlib.util.spec_from_file_location("initial_migration", revision_path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    source = revision_path.read_text(encoding="utf-8")
    assert 'op.create_table(' in source
    assert '"messages"' in source
    assert "ix_messages_created_at_id" in source
    assert "messages_text_not_blank" in source
    assert module.revision == "20261207_0001"
    assert module.down_revision is None
    assert callable(module.upgrade)
    assert callable(module.downgrade)


def test_create_message_rolls_back_session_on_database_error():
    session = MagicMock()
    session.execute.side_effect = OperationalError("INSERT", {}, Exception("down"))

    def override_get_session():
        yield session

    app.dependency_overrides[get_session] = override_get_session
    try:
        with TestClient(app) as client:
            response = client.post("/api/messages", json={"text": "hello"})
        assert response.status_code == 503
        session.rollback.assert_called_once()
        session.commit.assert_not_called()
    finally:
        app.dependency_overrides.clear()
