from app.rag.retriever import hybrid_retriever


class QueryExecutor:

    """
    Executes planner tasks.
    """

    def execute(self, question):

        return hybrid_retriever.retrieve(question)


query_executor = QueryExecutor()