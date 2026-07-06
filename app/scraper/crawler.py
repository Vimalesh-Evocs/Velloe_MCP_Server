from app.scraper.config import BASE_URL
from app.scraper.simple_scraper import simple_website_scraper


class WebsiteCrawler:
    def crawl(self):
        pages = simple_website_scraper.crawl()
        if pages:
            return [page["url"] for page in pages]
        return [BASE_URL]


website_crawler = WebsiteCrawler()
