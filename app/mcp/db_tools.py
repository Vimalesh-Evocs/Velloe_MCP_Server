from app.db.generic_repository import repo
from app.mcp.server import mcp


TABLE_MAP = {
    "capabilities": "capabilities",
    "case_studies": "case_studies",
    "case_study_results": "case_study_results",
    "companies": "companies",
    "contacts": "contacts",
    "faqs": "faqs",
    "knowledge_pages": "knowledge_pages",
    "leadership": "leadership",
    "locations": "locations",
    "operational_principles": "operational_principles",
    "performance_metrics": "performance_metrics",
    "product_features": "product_features",
    "products": "products",
    "services": "services"
}


class DBTools:

    STOP_WORDS = {
        "a",
        "an",
        "and",
        "about",
        "are",
        "company",
        "for",
        "from",
        "give",
        "have",
        "into",
        "is",
        "me",
        "named",
        "of",
        "on",
        "show",
        "tell",
        "the",
        "to",
        "what",
        "which",
        "who",
        "with",
    }

    def get_table_data(self, table_name: str):

        if table_name not in TABLE_MAP:
            return {"error": "Invalid table name"}

        return repo.fetch_all(TABLE_MAP[table_name])

    def query(self, query: str):
        normalized_query = query.strip().lower()

        if not normalized_query:
            return {
                "query": query,
                "mode": "empty",
                "results": []
            }

        if any(
            phrase in normalized_query
            for phrase in ["list tables", "show tables", "all tables"]
        ):
            return {
                "query": query,
                "mode": "list_tables",
                "results": list(TABLE_MAP.keys())
            }

        for table_name in TABLE_MAP:
            if table_name in normalized_query:
                return {
                    "query": query,
                    "mode": "table",
                    "table": table_name,
                    "results": self.get_table_data(table_name)
                }

        result = self.search_all(query)

        if not result["results"]:
            return {
                "query": query,
                "mode": "unavailable",
                "results": {}
            }

        return result

    def search_all(self, query: str, limit_per_table: int = 50):
        terms = self.search_terms(query)

        if not terms:
            return {
                "query": query,
                "mode": "search",
                "results": {}
            }

        results = {}

        for table_name, table in TABLE_MAP.items():
            try:
                rows = repo.fetch_all(table)
                matches = [
                    (self.match_score(row, terms), row)
                    for row in rows
                    if self.match_score(row, terms) > 0
                ]

                if matches:
                    matches.sort(key=lambda item: item[0], reverse=True)
                    results[table_name] = [
                        row
                        for score, row in matches[:limit_per_table]
                    ]
            except Exception:
                continue

        return {
            "query": query,
            "mode": "search",
            "results": results
        }

    def search_terms(self, query: str):
        normalized = "".join(
            char.lower() if char.isalnum() else " "
            for char in query
        )

        return [
            term
            for term in normalized.split()
            if len(term) > 2 and term not in self.STOP_WORDS
        ]

    def match_score(self, row: dict, terms: list[str]):
        if not terms:
            return 0

        row_text = " ".join(
            f"{key} {value}".lower()
            for key, value in row.items()
            if value is not None
        )

        score = 0

        for term in terms:
            if term in row_text:
                score += 1

        name_fields = [
            "question",
            "product_name",
            "service_name",
            "capability_name",
            "feature_name",
            "page_title",
            "title",
        ]

        name_text = " ".join(
            str(row.get(field, "")).lower()
            for field in name_fields
        )

        for term in terms:
            if term in name_text:
                score += 3

        return score


db_tools = DBTools()


@mcp.tool()
def list_tables():
    return list(TABLE_MAP.keys())


@mcp.tool()
def get_table_data(table_name: str):
    return db_tools.get_table_data(table_name)


@mcp.tool()
def search_all_tables(query: str):
    return db_tools.search_all(query)


@mcp.tool()
def query_database(query: str):
    return db_tools.query(query)
