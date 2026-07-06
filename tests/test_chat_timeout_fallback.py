from fastapi.testclient import TestClient

from app.ai.orchestrator import velloe_ai
from app.main import app


def test_chat_returns_database_answer_without_waiting_for_llm(monkeypatch):
    def fake_generate(messages, timeout=20):
        raise AssertionError("LLM should not be called for DB-backed answers")

    monkeypatch.setattr(
        "app.ai.orchestrator.llm_client.generate",
        fake_generate
    )

    response = TestClient(app).post(
        "/chat",
        json={"question": "show companies"}
    )

    assert response.status_code == 200
    assert response.json()["status"] == "success"
    assert "mission" in response.json()["answer"]
    assert "VELLOE" in response.json()["answer"]


def test_chat_database_answer_is_immediate(monkeypatch):
    called = {"llm": False}

    def fake_generate(messages, timeout=20):
        called["llm"] = True
        raise AssertionError("LLM should not be called for DB-backed answers")

    monkeypatch.setattr(
        "app.ai.orchestrator.llm_client.generate",
        fake_generate
    )

    answer = velloe_ai.ask("show companies")

    assert "VELLOE" in answer
    assert called["llm"] is False


def test_chat_formats_services_in_plain_language(monkeypatch):
    def fake_generate(messages, timeout=20):
        raise AssertionError("LLM should not be called for DB-backed answers")

    monkeypatch.setattr(
        "app.ai.orchestrator.llm_client.generate",
        fake_generate
    )

    answer = velloe_ai.ask("what are services of velloe")

    assert "VELLOE offers 6 services" in answer
    assert "Integrated Site Operations" in answer
    assert "service_name:" not in answer
    assert "created_at:" not in answer


def test_chat_returns_natural_unavailable_answer(monkeypatch):
    def fake_generate(messages, timeout=20):
        raise AssertionError("LLM should not be called for unavailable DB answers")

    monkeypatch.setattr(
        "app.ai.orchestrator.llm_client.generate",
        fake_generate
    )

    answer = velloe_ai.ask("what is the revenue of an unknown company named zzznotreal")

    assert "don't have enough information" in answer
    assert "not available in the database" in answer
    assert "VELLOE knowledge base" in answer


def test_chat_searches_database_for_related_unknown_route(monkeypatch):
    def fake_generate(messages, timeout=20):
        raise AssertionError("LLM should not be called for DB search answers")

    monkeypatch.setattr(
        "app.ai.orchestrator.llm_client.generate",
        fake_generate
    )

    answer = velloe_ai.ask("tell me about Veridian")

    assert "VELLOE knowledge base" in answer
    assert "Veridian" in answer


def test_definition_question_returns_focused_answer(monkeypatch):
    def fake_generate(messages, timeout=20):
        raise AssertionError("LLM should not be called for DB definition answers")

    monkeypatch.setattr(
        "app.ai.orchestrator.llm_client.generate",
        fake_generate
    )

    answer = velloe_ai.ask("what is Veridian AI")

    assert "Veridian AI is an AI-enabled sustainability and ESG intelligence platform" in answer
    assert "Product Portfolio" not in answer
    assert "Products:" not in answer
    assert "This answer is based" not in answer


def test_definition_question_for_esg_is_concise(monkeypatch):
    def fake_generate(messages, timeout=20):
        raise AssertionError("LLM should not be called for DB definition answers")

    monkeypatch.setattr(
        "app.ai.orchestrator.llm_client.generate",
        fake_generate
    )

    answer = velloe_ai.ask("what is ESG")

    assert "ESG" in answer
    assert "Product Portfolio" not in answer
    assert "Faqs:" not in answer
    assert "This answer is based" not in answer


def test_products_services_technologies_are_returned_as_table(monkeypatch):
    def fake_generate(messages, timeout=20):
        raise AssertionError("LLM should not be called for DB table answers")

    monkeypatch.setattr(
        "app.ai.orchestrator.llm_client.generate",
        fake_generate
    )

    answer = velloe_ai.ask(
        "give product and services along with technologies used in table format"
    )

    assert "| Type | Name | Description | Technologies / Capabilities Used |" in answer
    assert "| Product |" in answer
    assert "| Service |" in answer
    assert "Clarus" in answer
    assert "Integrated Site Operations" in answer
    assert "AI / Machine Learning" in answer


def test_services_along_with_product_returns_both_sections(monkeypatch):
    def fake_generate(messages, timeout=20):
        raise AssertionError("LLM should not be called for combined DB answers")

    monkeypatch.setattr(
        "app.ai.orchestrator.llm_client.generate",
        fake_generate
    )

    answer = velloe_ai.ask("give me services anolg with product")

    assert "Products:" in answer
    assert "Services:" in answer
    assert "Clarus" in answer
    assert "Integrated Site Operations" in answer
