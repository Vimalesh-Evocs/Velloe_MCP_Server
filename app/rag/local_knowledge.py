from __future__ import annotations

import json
import re
import hashlib
from pathlib import Path

from app.rag.embedder import embedding_generator
from app.rag.indexer import knowledge_indexer
from app.rag.vector_store import vector_store
from app.scraper.simple_scraper import simple_website_scraper


DATA_DIR = Path("app/data")
KNOWLEDGE_FILE = DATA_DIR / "velloe_pages.json"


SEED_PAGES = [
    {
        "url": "https://velloe.tech",
        "title": "VELLOE",
        "description": "Seed profile used when live scraping has not run yet.",
        "content": (
            "VELLOE is an infrastructure intelligence company focused on operations, "
            "AI execution, and enterprise transformation. VELLOE helps organizations "
            "understand infrastructure operations and apply intelligence-driven systems. "
            "Its mission is to transform infrastructure operations using intelligence "
            "and AI-driven systems. Its vision is to become a global leader in "
            "infrastructure intelligence. The company website is https://velloe.tech."
        ),
        "hash": "seed-velloe",
        "scraped_at": None,
    }
]


class LocalKnowledgeBase:
    FINANCIAL_TERMS = {
        "funding",
        "profit",
        "revenue",
        "share",
        "stock",
        "turnover",
        "valuation",
    }

    STOP_WORDS = {
        "about",
        "after",
        "also",
        "and",
        "any",
        "are",
        "can",
        "does",
        "for",
        "from",
        "give",
        "how",
        "into",
        "its",
        "me",
        "of",
        "on",
        "please",
        "related",
        "tell",
        "that",
        "the",
        "this",
        "to",
        "what",
        "when",
        "where",
        "which",
        "who",
        "why",
        "with",
    }

    def __init__(self, knowledge_file: Path = KNOWLEDGE_FILE):
        self.knowledge_file = knowledge_file

    def load_pages(self) -> list[dict]:
        if not self.knowledge_file.exists():
            self.save_pages(SEED_PAGES)

        try:
            pages = json.loads(self.knowledge_file.read_text(encoding="utf-8"))
        except Exception:
            pages = SEED_PAGES

        return [page for page in pages if page.get("content")]

    def save_pages(self, pages: list[dict]) -> None:
        for page in pages:
            page.setdefault("hash", self.content_hash(page.get("content", "")))

        DATA_DIR.mkdir(parents=True, exist_ok=True)
        self.knowledge_file.write_text(
            json.dumps(pages, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    def refresh(self) -> dict:
        pages = simple_website_scraper.crawl()

        if not pages:
            pages = SEED_PAGES
            status = "fallback"
            message = "Live scraping did not return pages, so seed Velloe data was kept."
        else:
            status = "success"
            message = f"Scraped {len(pages)} Velloe page(s)."

        self.save_pages(pages)
        vector_result = self.index_pages(pages)

        return {
            "status": status,
            "message": message,
            "pages": len(pages),
            "vector_store": vector_result,
        }

    def content_hash(self, text: str) -> str:
        return hashlib.sha256(text.encode("utf-8")).hexdigest()

    def index_pages(self, pages: list[dict]) -> dict:
        for page in pages:
            page.setdefault("hash", self.content_hash(page.get("content", "")))

        return knowledge_indexer.index_pages(pages, rebuild=True)

    def terms(self, text: str) -> list[str]:
        return [
            token
            for token in re.findall(r"[a-zA-Z0-9]+", text.lower())
            if len(token) > 2 and token not in self.STOP_WORDS
        ]

    def score_page(self, page: dict, terms: list[str]) -> int:
        haystack = " ".join(
            [
                page.get("title", ""),
                page.get("description", ""),
                page.get("content", ""),
            ]
        ).lower()

        title = page.get("title", "").lower()
        score = 0
        for term in terms:
            if term in haystack:
                score += haystack.count(term)
            if term in title:
                score += 4
        return score

    def search(self, question: str, limit: int = 4) -> list[dict]:
        vector_results = self.vector_search(question, limit=limit)
        if vector_results:
            return vector_results

        pages = self.load_pages()
        terms = self.terms(question)

        if not terms:
            return []

        ranked = [
            (self.score_page(page, terms), page)
            for page in pages
        ]
        ranked = [(score, page) for score, page in ranked if score > 0]
        ranked.sort(key=lambda item: item[0], reverse=True)

        return [page for score, page in ranked[:limit]]

    def vector_search(self, question: str, limit: int = 4) -> list[dict]:
        query_vector = embedding_generator.embed(question)
        results = vector_store.search(query_vector, limit=limit)
        pages = []

        for result in results:
            payload = result.get("payload") or {}
            text = payload.get("text")
            if not text:
                continue

            pages.append({
                "url": payload.get("url", ""),
                "title": payload.get("title", "Velloe"),
                "description": "Qdrant vector search result",
                "content": text,
                "hash": payload.get("hash"),
                "score": result.get("score"),
            })

        return pages

    def split_sentences(self, text: str) -> list[str]:
        compact = " ".join(text.split())
        return [
            sentence.strip()
            for sentence in re.split(r"(?<=[.!?])\s+", compact)
            if len(sentence.strip()) > 20
        ]

    def best_sentences(self, question: str, pages: list[dict], limit: int = 5) -> list[str]:
        terms = self.terms(question)
        scored = []

        for page in pages:
            for sentence in self.split_sentences(page.get("content", "")):
                sentence_lower = sentence.lower()
                score = sum(1 for term in terms if term in sentence_lower)
                if "velloe" in sentence_lower:
                    score += 1
                if score > 0:
                    scored.append((score, sentence))

        scored.sort(key=lambda item: item[0], reverse=True)

        selected = []
        seen = set()
        for _score, sentence in scored:
            key = sentence.lower()
            if key in seen:
                continue
            seen.add(key)
            selected.append(sentence)
            if len(selected) >= limit:
                break

        return selected

    def answer(self, question: str) -> str | None:
        question_terms = set(self.terms(question))
        if question_terms & self.FINANCIAL_TERMS:
            return None

        pages = self.search(question)
        if not pages:
            return None

        sentences = self.best_sentences(question, pages)
        if not sentences:
            sentences = [
                self.split_sentences(page.get("content", ""))[0]
                for page in pages
                if self.split_sentences(page.get("content", ""))
            ][:3]

        if not sentences:
            return None

        sources = []
        for page in pages:
            source = f"- {page.get('title') or 'Velloe'}: {page.get('url')}"
            if source not in sources:
                sources.append(source)

        return "\n".join(
            [
                "Answer:",
                sentences[0],
                "",
                "Key points:",
                *[f"- {sentence}" for sentence in sentences[1:]],
                "",
                "Sources:",
                *sources,
            ]
        ).strip()


local_knowledge = LocalKnowledgeBase()
