"""HTTP behavior relied on by the frontend."""

from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient

from app import create_app
from app.config import Config


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(Config, "UPLOAD_FOLDER", str(tmp_path))
    with TestClient(create_app()) as client:
        yield client


def test_health_and_existing_documentation_urls(client):
    assert client.get("/api/health").json() == {"status": "ok"}
    assert client.get("/apidocs/").status_code == 200
    paths = client.get("/apispec_1.json").json()["paths"]
    assert "get" in paths["/api/graph/task/{task_id}"]
    assert "get" in paths["/api/graph/build/status/{task_id}"]


@pytest.mark.parametrize("body", [b"{", b"[]", b"null", b""])
def test_invalid_bodies_preserve_route_errors(client, body):
    headers = {"Content-Type": "application/json"}
    response = client.post("/api/simulation/create", content=body, headers=headers)
    assert response.status_code == 400
    assert response.json() == {"success": False, "error": "project_id is required"}
    response = client.post("/api/agent/tools/quick_search", content=body, headers=headers)
    assert response.status_code == 400
    assert response.json() == {"success": False, "error": "A JSON object body is required."}


def test_ontology_upload(client, monkeypatch):
    generator = Mock()
    generator.generate.return_value = {"entity_types": [], "edge_types": []}
    monkeypatch.setattr("app.api.graph_routes.OntologyGenerator", lambda: generator)
    response = client.post(
        "/api/graph/ontology/generate",
        data={"simulation_requirement": "Test workflow", "project_name": "Example"},
        files=[("files", ("brief.txt", b"First document")), ("files", ("notes.txt", b"Second document"))],
    )
    assert response.status_code == 200, response.text
    data = response.json()["data"]
    assert data["project_name"] == "Example"
    assert [f["filename"] for f in data["files"]] == ["brief.txt", "notes.txt"]
    assert generator.generate.call_args.kwargs["document_text"] == ["First document", "Second document"]


def test_body_limit_including_chunked_requests(tmp_path):
    class SmallConfig(Config):
        UPLOAD_FOLDER = str(tmp_path)
        MAX_CONTENT_LENGTH = 10

    with TestClient(create_app(SmallConfig)) as client:
        for content in (b"x" * 11, iter([b"x" * 6, b"x" * 5])):
            response = client.post("/api/simulation/create", content=content, headers={"Content-Type": "application/json"})
            assert response.status_code == 413
            assert "error" in response.json()


def test_invalid_numeric_filters_use_defaults(client):
    response = client.get("/api/simulation/invalid/comments?limit=bad&offset=bad&post_id=bad")
    assert response.status_code == 404
    assert response.json()["error"] == "Invalid simulation ID"
