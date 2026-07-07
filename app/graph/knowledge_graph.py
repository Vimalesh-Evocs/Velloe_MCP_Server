from collections import defaultdict


class KnowledgeGraph:

    def __init__(self):

        self.graph = defaultdict(list)

        self.build()

    def build(self):

        self.graph["companies"] = [
            "services",
            "products",
            "leadership",
            "locations",
            "contacts",
            "knowledge_pages",
        ]

        self.graph["services"] = [
            "capabilities",
            "products",
            "case_studies",
            "knowledge_pages",
        ]

        self.graph["products"] = [
            "product_features",
            "case_studies",
            "performance_metrics",
            "knowledge_pages",
        ]

        self.graph["case_studies"] = [
            "case_study_results",
            "performance_metrics",
        ]

        self.graph["knowledge_pages"] = [
            "faqs"
        ]

        self.graph["metrics"] = ["products", "services", "case_studies"]
        self.graph["capabilities"] = ["services", "products"]

    def related_tables(self, table):

        return self.graph.get(table, [])

    def expand_context(self, table: str, depth: int = 1) -> list[str]:
        visited: set[str] = set()
        queue = [table]
        expanded: list[str] = []

        while queue and depth > 0:
            node = queue.pop()
            if node in visited:
                continue
            visited.add(node)
            neighbors = self.related_tables(node)
            expanded.extend(neighbors)
            queue.extend(neighbors)
            depth -= 1

        return sorted(set(expanded))


knowledge_graph = KnowledgeGraph()