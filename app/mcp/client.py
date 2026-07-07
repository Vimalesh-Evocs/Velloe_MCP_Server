from __future__ import annotations

import requests


class MCPClient:
    """Small SDK client for consuming the standalone MCP server from Python."""

    def __init__(self, url: str, api_key: str | None = None):
        self.url = url.rstrip("/")
        self.api_key = api_key
        self.session = requests.Session()

    def list_tools(self) -> list[dict]:
        headers = {}
        if self.api_key:
            headers["x-api-key"] = self.api_key
        response = self.session.get(f"{self.url}/tools", headers=headers, timeout=10)
        response.raise_for_status()
        return response.json().get("tools", [])

    def call_tool(self, name: str, payload: dict | None = None) -> dict:
        headers = {}
        if self.api_key:
            headers["x-api-key"] = self.api_key
        response = self.session.post(
            f"{self.url}/mcp",
            json={"tool": name, "arguments": payload or {}},
            headers=headers,
            timeout=10,
        )
        response.raise_for_status()
        return response.json()
