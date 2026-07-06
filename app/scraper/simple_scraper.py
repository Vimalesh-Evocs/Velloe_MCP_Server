from __future__ import annotations

from typing import Iterable
from urllib.parse import urldefrag, urljoin, urlparse

import requests
from bs4 import BeautifulSoup

from app.scraper.config import BASE_URL, MAX_PAGES, REQUEST_TIMEOUT, USER_AGENT
from app.scraper.page_parser import ParsedPage, page_parser


ASSET_EXTENSIONS = (
    ".css",
    ".gif",
    ".ico",
    ".jpeg",
    ".jpg",
    ".js",
    ".pdf",
    ".png",
    ".svg",
    ".webp",
    ".zip",
)


ScrapedPage = ParsedPage


class SimpleWebsiteScraper:
    """Small requests-based crawler for static website content."""

    def __init__(self, base_url: str = BASE_URL, max_pages: int = MAX_PAGES):
        self.base_url = self.normalize_url(base_url)
        self.max_pages = max_pages
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": USER_AGENT})

    def normalize_url(self, url: str) -> str:
        clean_url, _fragment = urldefrag(url.strip())
        if clean_url.endswith("/"):
            clean_url = clean_url[:-1]
        return clean_url

    def is_internal_page(self, url: str) -> bool:
        parsed_base = urlparse(self.base_url)
        parsed_url = urlparse(url)

        if parsed_url.scheme not in {"http", "https"}:
            return False

        if parsed_url.netloc != parsed_base.netloc:
            return False

        return not parsed_url.path.lower().endswith(ASSET_EXTENSIONS)

    def fetch(self, url: str) -> BeautifulSoup:
        response = self.session.get(url, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()

        content_type = response.headers.get("content-type", "")
        if "text/html" not in content_type and "application/xhtml" not in content_type:
            raise ValueError(f"Skipping non-HTML page: {url}")

        return BeautifulSoup(response.text, "html.parser")

    def discover_links(self, soup: BeautifulSoup, current_url: str) -> Iterable[str]:
        for anchor in soup.find_all("a", href=True):
            absolute_url = self.normalize_url(urljoin(current_url, anchor["href"]))
            if self.is_internal_page(absolute_url):
                yield absolute_url

    def clean_text(self, soup: BeautifulSoup) -> str:
        return page_parser.parse(self.base_url, soup).content

    def page_title(self, soup: BeautifulSoup) -> str:
        return page_parser.title(soup)

    def page_description(self, soup: BeautifulSoup) -> str:
        return page_parser.description(soup)

    def scrape_page(self, url: str) -> tuple[ScrapedPage, list[str]]:
        soup = self.fetch(url)
        links = list(self.discover_links(soup, url))
        page = page_parser.parse(url, soup)
        return page, links

    def crawl(self) -> list[dict]:
        queue = [self.base_url]
        visited = set()
        seen_hashes = set()
        pages = []

        while queue and len(pages) < self.max_pages:
            current_url = self.normalize_url(queue.pop(0))
            if current_url in visited:
                continue

            visited.add(current_url)

            try:
                page, links = self.scrape_page(current_url)
            except Exception:
                continue

            if page.content and page.content_hash not in seen_hashes:
                seen_hashes.add(page.content_hash)
                pages.append(page.as_dict())

            for link in links:
                if link not in visited and link not in queue:
                    queue.append(link)

        return pages


simple_website_scraper = SimpleWebsiteScraper()
