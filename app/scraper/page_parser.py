from __future__ import annotations

import hashlib
from dataclasses import dataclass
from datetime import datetime, timezone

from bs4 import BeautifulSoup

from app.scraper.html_cleaner import html_cleaner


@dataclass
class ParsedPage:
    url: str
    title: str
    description: str
    content: str
    content_hash: str
    scraped_at: str
    headings: list[dict]
    links: list[dict]

    def as_dict(self) -> dict:
        return {
            "url": self.url,
            "title": self.title,
            "description": self.description,
            "content": self.content,
            "hash": self.content_hash,
            "scraped_at": self.scraped_at,
            "headings": self.headings,
            "links": self.links,
        }


class PageParser:
    """Parses one HTML document into a structured page object."""

    def title(self, soup: BeautifulSoup) -> str:
        if soup.title and soup.title.string:
            return html_cleaner.normalize_text(soup.title.string)

        heading = soup.find("h1")
        if heading:
            return html_cleaner.normalize_text(heading.get_text(" ", strip=True))

        return "Velloe"

    def description(self, soup: BeautifulSoup) -> str:
        meta = soup.find("meta", attrs={"name": "description"})
        if meta and meta.get("content"):
            return html_cleaner.normalize_text(meta["content"])
        return ""

    def headings(self, soup: BeautifulSoup) -> list[dict]:
        headings = []
        for level in range(1, 7):
            for tag in soup.find_all(f"h{level}"):
                text = html_cleaner.normalize_text(tag.get_text(" ", strip=True))
                if text:
                    headings.append({"level": f"h{level}", "text": text})
        return headings

    def links(self, soup: BeautifulSoup) -> list[dict]:
        links = []
        for anchor in soup.find_all("a", href=True):
            links.append({
                "text": html_cleaner.normalize_text(anchor.get_text(" ", strip=True)),
                "href": anchor["href"],
            })
        return links

    def content_hash(self, content: str) -> str:
        return hashlib.sha256(content.encode("utf-8")).hexdigest()

    def parse(self, url: str, soup: BeautifulSoup) -> ParsedPage:
        clean_soup = html_cleaner.clean_soup(soup)
        content = html_cleaner.clean_text(clean_soup)

        return ParsedPage(
            url=url,
            title=self.title(clean_soup),
            description=self.description(clean_soup),
            content=content,
            content_hash=self.content_hash(content),
            scraped_at=datetime.now(timezone.utc).isoformat(),
            headings=self.headings(clean_soup),
            links=self.links(clean_soup),
        )


page_parser = PageParser()
