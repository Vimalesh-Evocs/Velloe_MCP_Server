from app.rag.local_knowledge import SEED_PAGES, local_knowledge
from app.scraper.simple_scraper import simple_website_scraper
from app.sync.database_sync import database_sync
from app.sync.vector_sync import vector_sync_service


class WebsiteSyncService:
    """Coordinates website crawl, cache updates, PostgreSQL sync, and Qdrant sync."""

    def sync_website(self) -> dict:
        existing_pages = local_knowledge.load_pages()
        existing_by_url = {
            page.get("url"): page
            for page in existing_pages
            if page.get("url")
        }

        crawled_pages = simple_website_scraper.crawl()

        if not crawled_pages:
            crawled_pages = SEED_PAGES
            crawl_status = "fallback"
            message = "Live scraping did not return pages, so seed Velloe data was kept."
        else:
            crawl_status = "success"
            message = f"Scraped {len(crawled_pages)} Velloe page(s)."

        changed_pages = self.changed_pages(crawled_pages, existing_by_url)
        deleted_pages = self.deleted_pages(crawled_pages, existing_by_url)
        previous_hashes = {
            page.get("url"): page.get("hash")
            for page in existing_pages
            if page.get("url") and page.get("hash")
        }

        db_results = self.sync_database(changed_pages)
        removed_vectors = vector_sync_service.remove_deleted_pages(deleted_pages)
        vector_result = vector_sync_service.sync_changed_pages(
            changed_pages,
            previous_hashes,
        )

        local_knowledge.save_pages(crawled_pages)

        return {
            "status": crawl_status,
            "message": message,
            "pages": len(crawled_pages),
            "changed_pages": len(changed_pages),
            "deleted_pages": len(deleted_pages),
            "database_sync": db_results,
            "removed_vectors_for_deleted_pages": removed_vectors,
            "vector_store": vector_result,
        }

    def changed_pages(
        self,
        crawled_pages: list[dict],
        existing_by_url: dict[str, dict],
    ) -> list[dict]:
        changed = []

        for page in crawled_pages:
            url = page.get("url")
            existing_page = existing_by_url.get(url)

            if existing_page is None:
                changed.append(page)
                continue

            if existing_page.get("hash") != page.get("hash"):
                changed.append(page)

        return changed

    def deleted_pages(
        self,
        crawled_pages: list[dict],
        existing_by_url: dict[str, dict],
    ) -> list[dict]:
        crawled_urls = {
            page.get("url")
            for page in crawled_pages
            if page.get("url")
        }

        return [
            page
            for url, page in existing_by_url.items()
            if url not in crawled_urls
        ]

    def sync_database(self, pages: list[dict]) -> dict:
        results = {}

        for page in pages:
            result = database_sync.sync_page({
                "url": page.get("url"),
                "title": page.get("title"),
                "content": page.get("content"),
                "hash": page.get("hash"),
                "scraped_at": page.get("scraped_at"),
            })
            results[result] = results.get(result, 0) + 1

        return results


website_sync_service = WebsiteSyncService()
