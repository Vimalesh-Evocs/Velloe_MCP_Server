# app/scraper/cleaner.py

import hashlib
import re
from datetime import datetime


class WebsiteCleaner:

    def __init__(self):

        # common boilerplate words
        self.ignore_patterns = [

            "cookie",

            "privacy policy",

            "accept all",

            "all rights reserved",

            "terms of use",

            "copyright",

            "linkedin",

            "youtube",

            "facebook",

            "instagram",

            "twitter",

            "back to top",

            "skip to content"

        ]

    # ---------------------------------------
    # Remove duplicate lines
    # ---------------------------------------

    def remove_duplicates(self, lines):

        seen = set()

        result = []

        for line in lines:

            line = line.strip()

            if not line:

                continue

            if line in seen:

                continue

            seen.add(line)

            result.append(line)

        return result

    # ---------------------------------------
    # Remove unwanted text
    # ---------------------------------------

    def remove_noise(self, lines):

        cleaned = []

        for line in lines:

            text = line.lower()

            ignore = False

            for pattern in self.ignore_patterns:

                if pattern in text:

                    ignore = True
                    break

            if not ignore:

                cleaned.append(line)

        return cleaned

    # ---------------------------------------
    # Normalize spaces
    # ---------------------------------------

    def normalize(self, text):

        text = re.sub(r"\s+", " ", text)

        return text.strip()

    # ---------------------------------------
    # Markdown generation
    # ---------------------------------------

    def generate_markdown(self, page):

        md = []

        md.append(f"# {page['title']}")

        md.append("")

        for h in page["headings"]:

            level = len(h["level"])

            md.append("#" * level + " " + h["text"])

            md.append("")

        for p in page["paragraphs"]:

            md.append(p)

            md.append("")

        return "\n".join(md)

    # ---------------------------------------
    # Plain Text generation
    # ---------------------------------------

    def generate_text(self, page):

        lines = []

        lines.append(page["title"])

        for h in page["headings"]:

            lines.append(h["text"])

        lines.extend(page["paragraphs"])

        for group in page["lists"]:

            lines.extend(group)

        lines = self.remove_duplicates(lines)

        lines = self.remove_noise(lines)

        text = "\n".join(lines)

        return self.normalize(text)

    # ---------------------------------------
    # SHA Hash
    # ---------------------------------------

    def generate_hash(self, text):

        return hashlib.sha256(

            text.encode("utf-8")

        ).hexdigest()

    # ---------------------------------------
    # Main cleaning
    # ---------------------------------------

    def clean(self, page):

        clean_text = self.generate_text(page)

        markdown = self.generate_markdown(page)

        return {

            "url": page["url"],

            "title": page["title"],

            "content": clean_text,

            "markdown": markdown,

            "hash": self.generate_hash(clean_text),

            "scraped_at": datetime.utcnow()

        }


website_cleaner = WebsiteCleaner()