from app.rag.embedder import embedding_generator


class EmbeddingService:
    def get_embedding(self, text: str):
        return embedding_generator.embed(text)


embedding_service = EmbeddingService()
