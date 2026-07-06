import hashlib
import logging

from app.config.settings import settings

logger = logging.getLogger(__name__)


class EmbeddingGenerator:
    """Creates embeddings with Sentence Transformers when available.

    The deterministic hash fallback keeps the platform runnable in lightweight
    local environments where the transformer model has not been installed yet.
    """

    def __init__(self):
        self.model_name = settings.EMBEDDING_MODEL
        self.backend = "hash"
        self.model = None
        self.vector_size = settings.FALLBACK_EMBEDDING_DIMENSION
        self.load_model()

    def load_model(self):
        if settings.EMBEDDING_BACKEND.lower() == "hash":
            return

        try:
            from sentence_transformers import SentenceTransformer

            self.model = SentenceTransformer(self.model_name)
            self.vector_size = self.model.get_sentence_embedding_dimension()
            self.backend = "sentence-transformers"
        except Exception as exc:
            logger.warning(
                "Sentence transformer embedding model unavailable; using hash fallback: %s",
                exc,
            )

    def embed(self, text: str):
        if self.model is not None:
            vector = self.model.encode(
                text,
                normalize_embeddings=True,
            )
            return vector.tolist()

        return self.hash_embed(text)

    def hash_embed(self, text: str):
        vector = [0.0] * self.vector_size

        for word in text.lower().split():
            digest = hashlib.sha256(word.encode("utf-8")).digest()
            index = int.from_bytes(digest[:2], "big") % self.vector_size
            vector[index] += 1.0

        magnitude = sum(value * value for value in vector) ** 0.5
        if magnitude:
            vector = [value / magnitude for value in vector]

        return vector

    def embed_chunks(self, chunks: list[dict]):
        return [
            {
                **chunk,
                "vector": self.embed(chunk["text"]),
            }
            for chunk in chunks
        ]

    def status(self):
        return {
            "backend": self.backend,
            "model": self.model_name if self.model is not None else "hash-fallback",
            "dimension": self.vector_size,
        }


embedding_generator = EmbeddingGenerator()
