from app.mcp.db_tools import db_tools
from app.rag.local_knowledge import local_knowledge
from app.rag.vector_store import vector_store


class HybridRetriever:
    """Combines structured PostgreSQL-style search with Qdrant semantic search."""

    def retrieve(self, question: str, semantic_limit: int = 5) -> dict:
        structured = self.retrieve_structured(question)
        semantic = local_knowledge.search(question, limit=semantic_limit)

        return {
            "question": question,
            "structured": structured,
            "semantic": semantic,
            "sources": self.sources(structured, semantic),
            "vector_store": vector_store.status(),
            "answer": local_knowledge.answer(question),
        }

    def retrieve_structured(self, question: str) -> dict:
        try:
            return db_tools.query(question)
        except Exception as exc:
            return {
                "query": question,
                "mode": "unavailable",
                "results": {},
                "error": str(exc),
            }

    def sources(self, structured: dict, semantic: list[dict]) -> list[dict]:
        sources = []

        if structured.get("results"):
            sources.append({
                "type": "postgresql",
                "mode": structured.get("mode"),
            })

        for item in semantic:
            sources.append({
                "type": "qdrant",
                "title": item.get("title"),
                "url": item.get("url"),
                "score": item.get("score"),
            })

        return sources


hybrid_retriever = HybridRetriever()
