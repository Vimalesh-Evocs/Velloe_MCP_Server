from __future__ import annotations

from typing import Any


class JoinEngine:
    """Builds structured business entities from multiple repository results."""

    def build_entity(self, entity_type: str, name: str, description: str | None = None, related: list[dict[str, Any]] | None = None) -> dict[str, Any]:
        return {
            "entity_type": entity_type,
            "name": name,
            "description": description,
            "related": related or [],
        }


join_engine = JoinEngine()
