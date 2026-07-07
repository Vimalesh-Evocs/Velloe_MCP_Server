class ToolRouter:
    """Selects domain tools dynamically based on the user query."""

    def route(self, question: str) -> str:
        q = question.lower()

        if "metric" in q or "metrics" in q or "performance" in q:
            return "search_metrics"

        if "product" in q or "solution" in q:
            return "search_products"

        if "service" in q or "capability" in q:
            return "search_services"

        if "case study" in q or "knowledge" in q:
            return "search_case_studies"

        if "faq" in q or "question" in q:
            return "search_faq"

        if "company" in q or "velloe" in q or "about" in q:
            return "get_company_info"

        return "search_knowledge"


tool_router = ToolRouter()


def route_tool(question: str):
    return tool_router.route(question)