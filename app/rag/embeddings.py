import requests


class EmbeddingService:

    def get_embedding(self, text: str):

        response = requests.post(
            "http://localhost:11434/api/embeddings",
            json={
                "model": "nomic-embed-text",
                "prompt": text
            }
        )

        return response.json()["embedding"]


embedding_service = EmbeddingService()