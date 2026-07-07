from __future__ import annotations

from typing import Any


class ContextBuilder:
    """Combines structured, semantic, graph, and memory context into one prompt-ready payload."""

    def build(
        self,
        question: str,
        structured_context: Any | None = None,
        semantic_context: Any | None = None,
        graph_context: Any | None = None,
        memory_context: Any | None = None,
        token_limit: int = 2500,
    ) -> dict:
        sections: list[str] = []
        sources: list[str] = []

        if structured_context:
            sections.append(self._normalize_section("Structured context", structured_context))
            sources.append("structured")

        if semantic_context:
            sections.append(self._normalize_section("Semantic context", semantic_context))
            sources.append("semantic")

        if graph_context:
            sections.append(self._normalize_section("Knowledge graph", graph_context))
            sources.append("graph")

        if memory_context:
            sections.append(self._normalize_section("Memory", memory_context))
            sources.append("memory")

        combined_context = "\n\n".join(section for section in sections if section)
        combined_context = self._trim_to_limit(combined_context, token_limit)

        return {
            "question": question,
            "combined_context": combined_context,
            "source_count": len(sources),
            "sources": sources,
        }

    def _normalize_section(self, title: str, payload: Any) -> str:
        if isinstance(payload, dict):
            return f"{title}:\n{self._stringify(payload)}"

        if isinstance(payload, list):
            items = [self._stringify(item) for item in payload if item is not None]
            return f"{title}:\n" + "\n".join(items) if items else ""

        return f"{title}:\n{str(payload)}"

    def _stringify(self, payload: Any) -> str:
        if isinstance(payload, dict):
            return " | ".join(f"{key}={value}" for key, value in payload.items() if value not in (None, ""))
        return str(payload)

    def _trim_to_limit(self, text: str, token_limit: int) -> str:
        if len(text) <= token_limit:
            return text

        return text[: max(0, token_limit - 40)].rstrip() + "..."


context_builder = ContextBuilder()
