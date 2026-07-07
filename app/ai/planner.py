from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class Task:
    source: str
    table: str
    action: str


class QueryPlanner:
    """Builds a retrieval plan from intent and entity cues."""

    def plan(self, question: str) -> list[Task]:
        q = question.lower()
        tasks: list[Task] = []

        if any(keyword in q for keyword in ["service", "services", "offering", "offerings"]):
            tasks.append(Task(source="sql", table="services", action="search"))

        if any(keyword in q for keyword in ["product", "products", "solution", "solutions"]):
            tasks.append(Task(source="sql", table="products", action="search"))

        if any(keyword in q for keyword in ["feature", "features", "capability", "capabilities"]):
            tasks.append(Task(source="sql", table="product_features", action="search"))

        if any(keyword in q for keyword in ["case study", "case studies", "success story"]):
            tasks.append(Task(source="sql", table="case_studies", action="search"))

        if any(keyword in q for keyword in ["knowledge", "document", "article", "website"]):
            tasks.append(Task(source="vector", table="knowledge", action="semantic"))

        if any(keyword in q for keyword in ["metric", "metrics", "performance", "outcome"]):
            tasks.append(Task(source="sql", table="performance_metrics", action="search"))

        if any(keyword in q for keyword in ["company", "velloe", "mission", "vision", "about"]):
            tasks.append(Task(source="sql", table="companies", action="search"))

        if not tasks:
            tasks.append(Task(source="vector", table="knowledge", action="semantic"))

        return tasks

    def infer_intent(self, question: str) -> str:
        q = question.lower()
        if any(keyword in q for keyword in ["service", "services", "offering", "offerings"]):
            return "service_lookup"
        if any(keyword in q for keyword in ["product", "products", "solution", "solutions"]):
            return "product_lookup"
        if any(keyword in q for keyword in ["case study", "case studies"]):
            return "case_study_lookup"
        if any(keyword in q for keyword in ["metric", "metrics", "performance", "outcome"]):
            return "metric_lookup"
        return "general_lookup"

    def detect_entities(self, question: str) -> list[str]:
        cleaned = [token for token in question.split() if token.isalnum()]
        stop_words = {"the", "a", "an", "show", "me", "tell", "about", "what", "which", "give", "list"}
        return [token for token in cleaned if token.lower() not in stop_words]


query_planner = QueryPlanner()