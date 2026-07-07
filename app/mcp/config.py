from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class MCPConfig:
    api_key: str = os.getenv("MCP_API_KEY", "demo-key")
    bearer_token: str | None = os.getenv("MCP_BEARER_TOKEN")
    rate_limit_per_minute: int = int(os.getenv("MCP_RATE_LIMIT_PER_MINUTE", "120"))
    max_concurrency: int = int(os.getenv("MCP_MAX_CONCURRENCY", "10"))
    host: str = os.getenv("MCP_HOST", "0.0.0.0")
    port: int = int(os.getenv("MCP_PORT", "8001"))
    transport: str = os.getenv("MCP_TRANSPORT", "http")


mcp_config = MCPConfig()
