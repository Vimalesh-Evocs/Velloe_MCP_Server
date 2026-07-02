from app.scraper.scraper import website_scraper
from app.sync.classifier import page_classifier


def main():

    print("\n" + "=" * 80)
    print("VELLOE WEBSITE SCRAPER")
    print("=" * 80)

    try:

        # Crawl website
        pages = website_scraper.crawl()

        print("\n")
        print("=" * 80)
        print("SCRAPED PAGES SUMMARY")
        print("=" * 80)

        if not pages:
            print("No pages were scraped.")
            return

        for index, page in enumerate(pages, start=1):

            table = page_classifier.classify(page)

            print(f"\nPage #{index}")
            print("-" * 80)
            print(f"Title         : {page.get('title', '')}")
            print(f"URL           : {page.get('url', '')}")
            print(f"Mapped Table  : {table}")
            print(f"Content Length: {len(page.get('content', ''))} characters")

            print("\nContent Preview:\n")

            preview = page.get("content", "")[:500]

            if preview:
                print(preview)
            else:
                print("No content extracted.")

            print("\n" + "-" * 80)

        print("\n")
        print("=" * 80)
        print("SCRAPING COMPLETED")
        print("=" * 80)
        print(f"Total Pages Scraped : {len(pages)}")

    except Exception as e:

        print("\n")
        print("=" * 80)
        print("SCRAPER FAILED")
        print("=" * 80)
        print(str(e))


if __name__ == "__main__":
    main()