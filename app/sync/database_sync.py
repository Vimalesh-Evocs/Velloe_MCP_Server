from app.utils.db_helper import get_db

from app.repositories.company_repository import company_repository
from app.repositories.service_repository import service_repository
from app.repositories.product_repository import product_repository
from app.repositories.knowledge_repository import knowledge_repository

from app.models.knowledge_page import KnowledgePage


class DatabaseSync:

    # ---------------------------------------------------
    # MAIN ROUTER
    # ---------------------------------------------------
    def save_page(self, page, table):

        with get_db() as db:

            print(f"\nUpdating table : {table}")

            if table == "companies":
                self.save_company(db, page)

            elif table == "services":
                self.save_services(db, page)

            elif table == "products":
                self.save_products(db, page)

            else:
                self.save_knowledge(db, page)

    # ---------------------------------------------------
    # COMPANY
    # ---------------------------------------------------
    def save_company(self, db, page):

        companies = company_repository.get_all(db)

        if not companies:
            print("No company record found.")
            return

        company = companies[0]

        company.about = page["content"]

        db.commit()

        print("Company updated successfully.")

    # ---------------------------------------------------
    # SERVICES
    # ---------------------------------------------------
    def save_services(self, db, page):

        services = service_repository.get_all(db)

        print(f"{len(services)} services already exist.")

        print("Service page scraped successfully.")

        # Phase 3:
        # Parse every service and update automatically

    # ---------------------------------------------------
    # PRODUCTS
    # ---------------------------------------------------
    def save_products(self, db, page):

        products = product_repository.get_all(db)

        print(f"{len(products)} products already exist.")

        print("Product page scraped successfully.")

        # Phase 3:
        # Parse product names

    # ---------------------------------------------------
    # KNOWLEDGE PAGE
    # ---------------------------------------------------
    def save_knowledge(self, db, page):

        slug = page["url"].split("/")[-1]

        existing = (

            db.query(KnowledgePage)

            .filter(KnowledgePage.slug == slug)

            .first()

        )

        if existing:

            existing.title = page["title"]
            existing.content = page["content"]
            existing.source = page["url"]

            db.commit()

            print("Knowledge page updated.")

        else:

            new_page = KnowledgePage(

                title=page["title"],

                slug=slug,

                page_type="Website",

                content=page["content"],

                source=page["url"]

            )

            db.add(new_page)

            db.commit()

            print("Knowledge page inserted.")


database_sync = DatabaseSync()