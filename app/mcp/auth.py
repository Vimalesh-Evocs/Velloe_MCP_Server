from __future__ import annotations

from fastapi import HTTPException, Request

from app.mcp.config import mcp_config


class MCPAuth:
    """Simple API-key and bearer-token authentication for the standalone MCP server."""

    def __init__(self, config=None):
        self.config = config or mcp_config

    def require_access(self, request: Request) -> None:
        api_key = request.headers.get("x-api-key")
        bearer = request.headers.get("authorization", "")

        if self.config.api_key and api_key == self.config.api_key:
            return

        if self.config.bearer_token and bearer == f"Bearer {self.config.bearer_token}":
            return

        raise HTTPException(status_code=401, detail="Invalid or missing API key")


mcp_auth = MCPAuth()
