from __future__ import annotations

from app.mcp.registry import mcp_registry


class ToolLoader:
    """Registers the built-in MCP tools into the standalone registry."""

    def register_defaults(self) -> None:
        mcp_registry.register(
            "get_services",
            "List VELLOE services",
            {"type": "object", "properties": {"query": {"type": "string"}}},
            category="services",
        )
        mcp_registry.register(
            "get_products",
            "List VELLOE products",
            {"type": "object", "properties": {"query": {"type": "string"}}},
            category="products",
        )
        mcp_registry.register(
            "get_case_studies",
            "List VELLOE case studies",
            {"type": "object", "properties": {"query": {"type": "string"}}},
            category="case_studies",
        )
        mcp_registry.register(
            "search_knowledge",
            "Search the VELLOE knowledge base",
            {"type": "object", "properties": {"query": {"type": "string"}}},
            category="knowledge",
        )
        mcp_registry.register(
            "search_vector",
            "Run a semantic vector search",
            {"type": "object", "properties": {"query": {"type": "string"}}},
            category="vector",
        )


tool_loader = ToolLoader()
tool_loader.register_defaults()
