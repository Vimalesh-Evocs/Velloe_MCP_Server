from __future__ import annotations

import re
from html import unescape

from bs4 import BeautifulSoup


class HtmlCleaner:
    """Removes website boilerplate and extracts normalized visible text."""

    UNWANTED_TAGS = (
        "script",
        "style",
        "noscript",
        "svg",
        "iframe",
        "form",
        "footer",
        "header",
        "nav",
    )

    NOISE_PATTERNS = (
        "accept all",
        "all rights reserved",
        "back to top",
        "cookie",
        "copyright",
        "facebook",
        "instagram",
        "linkedin",
        "privacy policy",
        "skip to content",
        "terms of use",
        "twitter",
        "youtube",
    )

    CONTENT_TAGS = ("h1", "h2", "h3", "h4", "p", "li", "td", "th")

    def clean_soup(self, soup: BeautifulSoup) -> BeautifulSoup:
        for tag in soup(self.UNWANTED_TAGS):
            tag.decompose()
        return soup

    def normalize_text(self, text: str) -> str:
        return re.sub(r"\s+", " ", unescape(text)).strip()

    def is_noise(self, text: str) -> bool:
        normalized = text.lower()
        return any(pattern in normalized for pattern in self.NOISE_PATTERNS)

    def visible_blocks(self, soup: BeautifulSoup) -> list[str]:
        blocks = []
        seen = set()

        for tag in soup.find_all(self.CONTENT_TAGS):
            text = self.normalize_text(tag.get_text(" ", strip=True))

            if len(text) < 20 or self.is_noise(text):
                continue

            key = text.lower()
            if key in seen:
                continue

            seen.add(key)
            blocks.append(text)

        return blocks

    def clean_text(self, soup: BeautifulSoup) -> str:
        clean_soup = self.clean_soup(soup)
        return "\n".join(self.visible_blocks(clean_soup))


html_cleaner = HtmlCleaner()
