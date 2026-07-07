from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_mcp_info_endpoint_is_protected_and_discoverable():
    response = client.get("/mcp")
    assert response.status_code == 401

    response = client.get(
        "/mcp",
        headers={"x-api-key": "demo-key"},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ready"
    assert payload["tools"]


def test_tools_endpoint_lists_metadata():
    response = client.get(
        "/tools",
        headers={"x-api-key": "demo-key"},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["count"] >= 1
    assert payload["tools"][0]["name"]


def test_health_and_version_endpoints_work():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

    response = client.get("/version")
    assert response.status_code == 200
    assert response.json()["version"]
