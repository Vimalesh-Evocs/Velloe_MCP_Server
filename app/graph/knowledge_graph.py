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

    def related_tables(self, table):

        return self.graph.get(table, [])


knowledge_graph = KnowledgeGraph()