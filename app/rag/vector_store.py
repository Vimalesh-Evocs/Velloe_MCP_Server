from sqlalchemy import text


class VectorStore:

    def save_embedding(self, db, content: str, embedding: list, metadata: dict):

        db.execute(
            text("""
                INSERT INTO knowledge_vectors (content, embedding, metadata)
                VALUES (:content, :embedding, :metadata)
            """),
            {
                "content": content,
                "embedding": embedding,
                "metadata": metadata
            }
        )

        db.commit()

    def search(self, db, query_embedding: list, limit: int = 5):

        result = db.execute(
            text("""
                SELECT content, metadata
                FROM knowledge_vectors
                ORDER BY embedding <-> :query_embedding
                LIMIT :limit
            """),
            {
                "query_embedding": query_embedding,
                "limit": limit
            }
        )

        return result.fetchall()


vector_store = VectorStore()