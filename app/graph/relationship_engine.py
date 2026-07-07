from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class Relationship:
    source: str
    target: str
    relation: str


class RelationshipEngine:
    """Builds lightweight relationships between business entities."""

    def build_relationships(self, entity_type: str, entity_name: str, related_entities: list[dict[str, Any]]) -> list[Relationship]:
        relationships: list[Relationship] = []
        for related in related_entities:
            relationships.append(
                Relationship(
                    source=entity_name,
                    target=str(related.get("name") or related.get("title") or related.get("id")),
                    relation=f"{entity_type}_related_to_{related.get('type', 'entity')}",
                )
            )
        return relationships


relationship_engine = RelationshipEngine()
