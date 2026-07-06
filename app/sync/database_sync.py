# app/sync/database_sync.py

from datetime import datetime

from app.config.database import SessionLocal

from app.models.knowledge_page import KnowledgePage
from app.rag.local_knowledge import local_knowledge


class DatabaseSync:

    def __init__(self):
        pass

    # -------------------------
    # Find page by URL
    # -------------------------

    def find_page(self, db, url):

        return (

            db.query(KnowledgePage)

            .filter(KnowledgePage.url == url)

            .first()

        )

    # -------------------------
    # Insert
    # -------------------------

    def insert_page(self, db, page):

        record = KnowledgePage(

            title=page["title"],

            slug=self.make_slug(page["title"]),

            page_category="Website",

            content=page["content"],

            source="Website Scraper",

            url=page["url"],

            content_hash=page["hash"],

            scraped_at=page["scraped_at"]

        )

        db.add(record)

        db.commit()

        print("Inserted:", page["title"])

    # -------------------------
    # Update
    # -------------------------

    def update_page(

        self,

        db,

        existing,

        page

    ):

        existing.title = page["title"]

        existing.content = page["content"]

        existing.content_hash = page["hash"]

        existing.scraped_at = page["scraped_at"]

        existing.last_updated = datetime.utcnow()

        db.commit()

        print("Updated:", page["title"])

    # -------------------------
    # Sync one page
    # -------------------------

    def sync_page(self, page):

        db = SessionLocal()

        try:

            existing = self.find_page(

                db,

                page["url"]

            )

            if existing is None:

                self.insert_page(

                    db,

                    page

                )

                return "inserted"

            if existing.content_hash == page["hash"]:

                print(

                    "No Changes:",

                    page["title"]

                )

                return "unchanged"

            self.update_page(

                db,

                existing,

                page

            )

            return "updated"

        except Exception:
            pages = local_knowledge.load_pages()
            synced_page = {
                "url": page["url"],
                "title": page["title"],
                "description": "",
                "content": page["content"],
                "scraped_at": str(page["scraped_at"]),
            }

            pages = [
                existing
                for existing in pages
                if existing.get("url") != synced_page["url"]
            ]
            pages.append(synced_page)
            local_knowledge.save_pages(pages)

            return "cached"

        finally:

            db.close()

    # -------------------------
    # Slug Generator
    # -------------------------

    def make_slug(

        self,

        title

    ):

        return (

            title

            .lower()

            .replace(" ", "-")

            .replace("/", "-")

        )


database_sync = DatabaseSync()
