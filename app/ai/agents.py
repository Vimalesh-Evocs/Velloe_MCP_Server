from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class AgentResponse:
    role: str
    content: str


class SupervisorAgent:
    def handle(self, question: str, context: Any | None = None) -> AgentResponse:
        return AgentResponse("supervisor", f"Reviewing query: {question}")


class PlannerAgent:
    def handle(self, question: str) -> AgentResponse:
        return AgentResponse("planner", f"Planning retrieval for: {question}")


class RetrievalAgent:
    def handle(self, question: str) -> AgentResponse:
        return AgentResponse("retrieval", f"Retrieving evidence for: {question}")


class ReasoningAgent:
    def handle(self, question: str, context: Any | None = None) -> AgentResponse:
        return AgentResponse("reasoning", f"Reasoning with context: {str(context)[:200]}")


class ValidationAgent:
    def handle(self, question: str, answer: str | None) -> AgentResponse:
        return AgentResponse("validation", f"Validating answer for: {question}")


class FormatterAgent:
    def handle(self, question: str, answer: str | None) -> AgentResponse:
        return AgentResponse("formatter", answer or "")


supervisor_agent = SupervisorAgent()
planner_agent = PlannerAgent()
retrieval_agent = RetrievalAgent()
reasoning_agent = ReasoningAgent()
validation_agent = ValidationAgent()
formatter_agent = FormatterAgent()
