from fastapi.testclient import TestClient

from app.main import app


TABLES = [
    "capabilities",
    "case_studies",
    "case_study_results",
    "companies",
    "contacts",
    "faqs",
    "knowledge_pages",
    "leadership",
    "locations",
    "operational_principles",
    "performance_metrics",
    "product_features",
    "products",
    "services",
]


def test_can_list_all_tables():
    response = TestClient(app).get("/tables")

    assert response.status_code == 200
    assert response.json()["count"] == 14
    assert response.json()["tables"] == TABLES


def test_can_fetch_all_tables():
    client = TestClient(app)

    for table in TABLES:
        response = client.get(f"/tables/{table}")

        assert response.status_code == 200
        assert response.json()["table"] == table
        assert isinstance(response.json()["data"], list)


def test_query_can_list_tables():
    response = TestClient(app).post(
        "/query",
        json={"query": "list tables"}
    )

    assert response.status_code == 200
    assert response.json()["mode"] == "list_tables"
    assert response.json()["results"] == TABLES


def test_query_can_fetch_named_table():
    response = TestClient(app).post(
        "/query",
        json={"query": "show companies"}
    )

    assert response.status_code == 200
    assert response.json()["mode"] == "table"
    assert response.json()["table"] == "companies"
    assert isinstance(response.json()["results"], list)


def test_query_can_search_all_tables():
    response = TestClient(app).get("/query", params={"q": "VELLOE"})

    assert response.status_code == 200
    assert response.json()["mode"] == "search"
    assert isinstance(response.json()["results"], dict)
    assert response.json()["results"]
