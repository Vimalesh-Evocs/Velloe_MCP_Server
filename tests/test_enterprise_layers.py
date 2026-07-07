from fastapi.testclient import TestClient

from app.ai.context_builder import context_builder
from app.ai.planner import query_planner
from app.main import app


def test_planner_expands_services_and_products_tasks():
    plan = query_planner.plan("show me services and products")

    tables = {task.table for task in plan}

    assert "services" in tables
    assert "products" in tables


def test_context_builder_deduplicates_and_keeps_memory_context():
    context = context_builder.build(
        "show me services",
        structured_context=[{"name": "Integrated Site Operations"}],
        semantic_context=[{"title": "Velloe services", "content": "services"}],
        graph_context=["services"],
        memory_context=["previously asked about services"],
    )

    assert "Integrated Site Operations" in context["combined_context"]
    assert "previously asked about services" in context["combined_context"]
    assert context["source_count"] >= 3


def test_external_mcp_link_endpoint_returns_connection_details():
    response = TestClient(app).get("/external/mcp-link")

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "success"
    assert payload["link"]["transport"] == "streamable-http"
    assert "mcp" in payload["link"]["instructions"].lower()
