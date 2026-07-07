from __future__ import annotations

from typing import Any


class ResponseValidator:
    """Validates answer quality before returning it to the caller."""

    def validate(self, question: str, answer: str | None, context: Any) -> dict:
        normalized_answer = (answer or "").strip()
        has_context = self._has_context(context)
        is_empty = not normalized_answer or normalized_answer.lower().startswith("llm error")

        if is_empty:
            return {
                "valid": False,
                "reason": "empty_response",
                "should_retry": True,
            }

        if not has_context and self._looks_like_hallucination(normalized_answer):
            return {
                "valid": False,
                "reason": "hallucination_risk",
                "should_retry": True,
            }

        if self._has_duplicate_context(context):
            return {
                "valid": False,
                "reason": "duplicate_context",
                "should_retry": True,
            }

        return {
            "valid": True,
            "reason": "ok",
            "should_retry": False,
        }

    def _has_context(self, context: Any) -> bool:
        if context is None:
            return False
        if isinstance(context, dict):
            if context.get("mode") in {"empty", "unavailable"}:
                return False
            if context.get("results") in ({}, []):
                return False
            return True
        if isinstance(context, list):
            return bool(context)
        return bool(str(context).strip())

    def _has_duplicate_context(self, context: Any) -> bool:
        if isinstance(context, dict) and isinstance(context.get("results"), list):
            return len(context["results"]) > 1 and len({str(item) for item in context["results"]}) < len(context["results"])
        return False

    def _looks_like_hallucination(self, answer: str) -> bool:
        generic_phrases = (
            "i think",
            "probably",
            "maybe",
            "i believe",
            "it seems",
        )
        return any(phrase in answer.lower() for phrase in generic_phrases)


response_validator = ResponseValidator()
