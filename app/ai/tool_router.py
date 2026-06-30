def route_tool(question: str):

    q = question.lower()

    # ---------------- COMPANY ----------------
    if "company" in q or "velloe" in q or "about" in q:
        return "get_company_info"

    # ---------------- SERVICES ----------------
    if "service" in q or "capability" in q:
        return "get_services"

    # ---------------- PRODUCTS ----------------
    if "product" in q or "solution" in q:
        return "get_products"

    # ---------------- KNOWLEDGE ----------------
    if "case study" in q or "knowledge" in q:
        return "search_knowledge"

    # ---------------- FAQ ----------------
    if "faq" in q or "question" in q:
        return "search_faq"

    # DEFAULT
    return "get_company_info"