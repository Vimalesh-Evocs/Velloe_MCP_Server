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

        return self.search_all(query)

    def search_all(self, query: str, limit_per_table: int = 50):
        normalized_query = query.strip().lower()

        results = {}

        for table_name, table in TABLE_MAP.items():
            try:
                rows = repo.fetch_all(table)
                matches = [
                    row
                    for row in rows
                    if self.row_matches(row, normalized_query)
                ]

                if matches:
                    results[table_name] = matches[:limit_per_table]
            except Exception:
                continue

        return {
            "query": query,
            "mode": "search",
            "results": results
        }

    def row_matches(self, row: dict, query: str):
        if not query:
            return False

        return any(
            query in str(key).lower()
            or query in str(value).lower()
            for key, value in row.items()
            if value is not None
        )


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
