from __future__ import annotations

from fastapi import Request


class MCPHealth:
    """Health and status helpers for the standalone MCP platform."""

    def get_status(self, request: Request) -> dict:
        return {
            "status": "ok",
            "service": "velloe-mcp",
            "transport": "http",
            "endpoint": "/mcp",
        }


mcp_health = MCPHealth()
