from app.rag.indexer import knowledge_indexer
from app.rag.vector_store import vector_store


class VectorSyncService:
    """Keeps Qdrant vectors aligned with changed website pages."""

    def sync_changed_pages(
        self,
        changed_pages: list[dict],
        previous_hashes: dict[str, str],
    ) -> dict:
        for page in changed_pages:
            old_hash = previous_hashes.get(page.get("url"))
            if old_hash:
                vector_store.delete_page(old_hash)

        if not changed_pages:
            return {
                "backend": vector_store.status()["backend"],
                "vectors": 0,
                "chunks": 0,
                "status": vector_store.status(),
            }

        return knowledge_indexer.index_pages(changed_pages, rebuild=False)

    def remove_deleted_pages(self, deleted_pages: list[dict]) -> int:
        removed = 0
        for page in deleted_pages:
            page_hash = page.get("hash")
            if page_hash:
                vector_store.delete_page(page_hash)
                removed += 1
        return removed


vector_sync_service = VectorSyncService()
