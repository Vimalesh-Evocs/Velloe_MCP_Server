from bs4 import BeautifulSoup

from app.rag.local_knowledge import SEED_PAGES
from app.scraper.page_parser import page_parser
from app.scraper.simple_scraper import simple_website_scraper


class WebsiteParser:
    def remove_unwanted(self, soup):
        for tag in soup(["script", "style", "noscript", "svg", "footer", "header", "nav", "iframe"]):
            tag.decompose()
        return soup

    def get_title(self, soup):
        return page_parser.title(soup)

    def get_meta_description(self, soup):
        return page_parser.description(soup)

    def get_headings(self, soup):
        headings = []
        for level in range(1, 7):
            for tag in soup.find_all(f"h{level}"):
                text = tag.get_text(" ", strip=True)
                if text:
                    headings.append({"level": f"h{level}", "text": text})
        return headings

    def get_paragraphs(self, soup):
        paragraphs = []
        for tag in soup.find_all(["p", "section", "article"]):
            text = " ".join(tag.get_text(" ", strip=True).split())
            if len(text) > 20 and text not in paragraphs:
                paragraphs.append(text)
        return paragraphs

    def get_lists(self, soup):
        lists = []
        for list_tag in soup.find_all(["ul", "ol"]):
            items = [
                " ".join(item.get_text(" ", strip=True).split())
                for item in list_tag.find_all("li")
            ]
            items = [item for item in items if item]
            if items:
                lists.append(items)
        return lists

    def get_tables(self, soup):
        tables = []
        for table in soup.find_all("table"):
            rows = []
            for tr in table.find_all("tr"):
                cols = [
                    cell.get_text(" ", strip=True)
                    for cell in tr.find_all(["th", "td"])
                ]
                if cols:
                    rows.append(cols)
            if rows:
                tables.append(rows)
        return tables

    def get_images(self, soup):
        return [
            {"src": image.get("src"), "alt": image.get("alt", "")}
            for image in soup.find_all("img")
            if image.get("src")
        ]

    def get_links(self, soup):
        return [
            {"text": anchor.get_text(" ", strip=True), "href": anchor.get("href")}
            for anchor in soup.find_all("a", href=True)
        ]

    def get_text(self, soup):
        return soup.get_text("\n", strip=True)

    def fallback_page(self, url):
        seed = SEED_PAGES[0]
        content = seed["content"]
        return {
            "url": url,
            "title": seed["title"],
            "meta_description": seed["description"],
            "headings": [{"level": "h1", "text": seed["title"]}],
            "paragraphs": [content],
            "lists": [],
            "tables": [],
            "images": [],
            "links": [{"text": "Velloe website", "href": seed["url"]}],
            "text": content,
        }

    def parse(self, url):
        try:
            soup = simple_website_scraper.fetch(url)
        except Exception:
            return self.fallback_page(url)

        parsed_page = page_parser.parse(url, soup)

        return {
            "url": url,
            "title": parsed_page.title,
            "meta_description": parsed_page.description,
            "headings": parsed_page.headings,
            "paragraphs": self.get_paragraphs(soup),
            "lists": self.get_lists(soup),
            "tables": self.get_tables(soup),
            "images": self.get_images(soup),
            "links": parsed_page.links,
            "text": parsed_page.content,
        }


website_parser = WebsiteParser()
