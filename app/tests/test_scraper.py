from app.scraper.crawler import website_crawler

urls = website_crawler.crawl()

print()

print("=" * 80)

print(f"Total Pages : {len(urls)}")

print("=" * 80)

for url in urls:

    print(url)