from __future__ import annotations

import importlib
from pathlib import Path

import pytest
from fastapi.testclient import TestClient


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    db_path = tmp_path / "speclab.db"
    data_dir = tmp_path / "data"
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{db_path}")
    monkeypatch.setenv("DATA_DIR", str(data_dir))

    from app.core.config import get_settings
    from app.db.session import get_engine, get_session_maker

    get_settings.cache_clear()
    get_engine.cache_clear()
    get_session_maker.cache_clear()

    import app.main as main

    importlib.reload(main)
    with TestClient(main.app) as test_client:
        yield test_client


def auth_header(token: str) -> dict[str, str]:
    return {"X-Session-Token": token}


def test_health_and_login(client: TestClient) -> None:
    assert client.get("/health").json() == {"status": "ok"}
    response = client.post("/api/auth/login", json={"username": "admin", "password": "admin123"})
    assert response.status_code == 200
    assert response.json()["token_type"] == "session"


def test_workspace_project_generation_flow(client: TestClient) -> None:
    token = client.post("/api/auth/login", json={"username": "admin", "password": "admin123"}).json()["access_token"]
    headers = auth_header(token)

    workspace = client.post(
        "/api/workspaces",
        headers=headers,
        json={"slug": "docs-lab", "name": "Docs Lab", "description": "Test workspace"},
    )
    assert workspace.status_code == 201
    workspace_id = workspace.json()["id"]

    project = client.post(
        f"/api/workspaces/{workspace_id}/projects",
        headers=headers,
        json={"name": "Orders API", "summary": "Order lifecycle", "api_style": "rest", "tags": ["orders"]},
    )
    assert project.status_code == 201
    project_id = project.json()["id"]

    schema = client.post(
        f"/api/projects/{project_id}/schemas",
        headers=headers,
        json={
            "kind": "endpoint",
            "name": "List orders",
            "path": "/orders",
            "description": "Returns orders",
            "fields": {"properties": {"orderId": {"type": "string"}}},
            "tags": ["orders"],
        },
    )
    assert schema.status_code == 201

    generation = client.post(
        f"/api/projects/{project_id}/artifacts/generate",
        headers=headers,
        json={"formats": ["openapi_json", "html"]},
    )
    assert generation.status_code == 201
    assert len(generation.json()["created"]) == 2

    search = client.get("/api/search", headers=headers, params={"workspace_id": workspace_id, "q": "orders"})
    assert search.status_code == 200
    assert search.json()


def test_lint_endpoint(client: TestClient) -> None:
    token = client.post("/api/auth/login", json={"username": "admin", "password": "admin123"}).json()["access_token"]
    response = client.post(
        "/api/admin/lint",
        headers=auth_header(token),
        json={"name": "user_profile", "description": "", "fields": {"ref": "user_profile"}, "kind": "graphql"},
    )
    assert response.status_code == 200
    assert response.json()["issues"]
