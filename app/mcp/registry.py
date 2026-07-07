from __future__ import annotations

from typing import Any


class ToolRegistry:
    """Registry for standalone MCP tools."""

    def __init__(self):
        self._tools: list[dict[str, Any]] = []

    def register(self, name: str, description: str, input_schema: dict[str, Any] | None = None, category: str = "general") -> None:
        self._tools.append(
            {
                "name": name,
                "description": description,
                "input_schema": input_schema or {"type": "object", "properties": {}},
                "category": category,
                "version": "1.0",
                "tags": [category],
            }
        )

    def list_tools(self) -> list[dict[str, Any]]:
        return list(self._tools)


mcp_registry = ToolRegistry()
