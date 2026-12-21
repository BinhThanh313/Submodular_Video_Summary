from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from vidsum.api.main import create_app
from vidsum.settings import Settings


def test_health_checks_database(tmp_path: Path) -> None:
    settings = Settings(database_url=f"sqlite:///{tmp_path / 'health.db'}")
    client = TestClient(create_app(settings))
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
