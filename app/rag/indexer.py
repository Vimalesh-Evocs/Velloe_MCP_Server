from app.rag.chunker import chunk_generator
from app.rag.embedder import embedding_generator
from app.rag.vector_store import vector_store


class KnowledgeIndexer:
    """Indexes cleaned website pages into the configured vector store."""

    def index_pages(self, pages: list[dict], rebuild: bool = True) -> dict:
        chunks = []
        for page in pages:
            if page.get("content"):
                chunks.extend(chunk_generator.create_chunks(page))

        embedded_chunks = embedding_generator.embed_chunks(chunks)

        if rebuild:
            vector_store.recreate(vector_size=embedding_generator.vector_size)

        upload_result = vector_store.upload(embedded_chunks)

        return {
            **upload_result,
            "chunks": len(chunks),
            "embedding": embedding_generator.status(),
            "status": vector_store.status(),
        }


knowledge_indexer = KnowledgeIndexer()
