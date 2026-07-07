from __future__ import annotations

from typing import Any

from app.mcp.registry import mcp_registry


class ToolDiscovery:
    """Provides tool metadata to clients and docs."""

    def list(self) -> list[dict[str, Any]]:
        return mcp_registry.list_tools()


tool_discovery = ToolDiscovery()
