from app.rag.embeddings import embedding_service
from app.rag.vector_store import vector_store


class Retriever:

    def search(self, db, query: str):

        query_embedding = embedding_service.get_embedding(query)

        results = vector_store.search(db, query_embedding)

        return [
            {
                "content": r[0],
                "metadata": r[1]
            }
            for r in results
        ]


retriever = Retriever()