import requests

from app.scraper.config import BASE_URL
from app.scraper.config import HEADERS
from app.scraper.config import TIMEOUT

from app.scraper.crawler import discover_links
from app.scraper.parser import parse_page

from app.sync.classifier import page_classifier
from app.sync.database_sync import database_sync


class WebsiteScraper:

    def crawl(self):

        print("=" * 70)
        print("Starting Website Crawl")
        print("=" * 70)

        pages = []

        links = discover_links(BASE_URL)

        links.add(BASE_URL)

        print(f"Discovered {len(links)} pages\n")

        for url in sorted(links):

            try:

                print(f"Scraping -> {url}")

                response = requests.get(

                    url,

                    headers=HEADERS,

                    timeout=TIMEOUT

                )

                page = parse_page(

                    response.text,

                    url

                )

                pages.append(page)

                # ---------------------------
                # Detect table
                # ---------------------------

                table = page_classifier.classify(page)

                print(f"Detected Table : {table}")

                # ---------------------------
                # Update PostgreSQL
                # ---------------------------

                database_sync.save_page(

                    page,

                    table

                )

            except Exception as e:

                print()

                print("Failed")

                print(url)

                print(e)

        print()

        print("=" * 70)

        print(f"Completed")

        print(f"Pages Scraped : {len(pages)}")

        print("=" * 70)

        return pages


website_scraper = WebsiteScraper()