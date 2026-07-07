from app.ai.tool_router import tool_router
from app.graph.knowledge_graph import knowledge_graph
from app.memory.chat_memory import chat_memory
from app.formatter.response_formatter import response_formatter
from app.services.join_engine import join_engine


def test_knowledge_graph_exposes_related_entities():
    related = knowledge_graph.related_tables("services")
    assert "capabilities" in related
    assert "case_studies" in related


def test_tool_router_selects_dynamic_tools_for_domain_queries():
    tool = tool_router.route("show me metrics")
    assert tool == "search_metrics"

    tool = tool_router.route("search products")
    assert tool == "search_products"


def test_chat_memory_tracks_preferences_and_entities():
    chat_memory.clear()
    chat_memory.add("user", "I prefer markdown")
    chat_memory.add_preference("response_format", "markdown")
    chat_memory.add_entity("product", "Clarus")

    assert chat_memory.get_preference("response_format") == "markdown"
    assert "Clarus" in chat_memory.get_frequent_entities()


def test_join_engine_builds_business_entities():
    payload = join_engine.build_entity(
        entity_type="product",
        name="Clarus",
        description="AI-enabled sustainability platform",
        related=[{"type": "service", "name": "Integrated Site Operations"}],
    )

    assert payload["entity_type"] == "product"
    assert payload["name"] == "Clarus"
    assert payload["related"][0]["name"] == "Integrated Site Operations"


def test_response_formatter_detects_markdown_and_tables():
    assert response_formatter.detect_format("return markdown") == "markdown"
    assert response_formatter.detect_format("show table") == "table"
