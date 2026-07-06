import hashlib

from app.config.settings import settings

try:
    from qdrant_client import QdrantClient
    from qdrant_client.models import (
        Distance,
        FieldCondition,
        Filter,
        MatchValue,
        PointStruct,
        VectorParams,
    )
except Exception:
    QdrantClient = None
    Distance = None
    FieldCondition = None
    Filter = None
    MatchValue = None
    PointStruct = None
    VectorParams = None


class VectorStore:
    def __init__(self, host=None, port=None, vector_size=None):
        self.collection = settings.QDRANT_COLLECTION
        host = host or settings.QDRANT_HOST
        port = port or settings.QDRANT_PORT
        self.vector_size = vector_size or settings.FALLBACK_EMBEDDING_DIMENSION
        self.points = {}
        self.client = None
        self.backend = "memory"

        if QdrantClient is not None:
            try:
                self.client = QdrantClient(host=host, port=port, timeout=3)
                self.backend = "qdrant"
            except Exception:
                self.client = None
                self.backend = "memory"

    def create_collection(self):
        if self.client is None:
            return None

        collections = self.client.get_collections()
        names = [collection.name for collection in collections.collections]

        if self.collection in names:
            return None

        self.client.create_collection(
            collection_name=self.collection,
            vectors_config=VectorParams(
                size=self.vector_size,
                distance=Distance.COSINE,
            ),
        )

    def generate_point_id(self, chunk_id: str):
        return int(hashlib.md5(chunk_id.encode()).hexdigest()[:16], 16)

    def upload(self, embedded_chunks):
        if embedded_chunks:
            self.vector_size = len(embedded_chunks[0]["vector"])

        if self.client is not None:
            self.create_collection()
            points = [
                PointStruct(
                    id=self.generate_point_id(chunk["chunk_id"]),
                    vector=chunk["vector"],
                    payload={
                        "chunk_id": chunk["chunk_id"],
                        "chunk_index": chunk["chunk_index"],
                        "title": chunk["title"],
                        "url": chunk["url"],
                        "text": chunk["text"],
                        "hash": chunk["hash"],
                    },
                )
                for chunk in embedded_chunks
            ]

            self.client.upsert(
                collection_name=self.collection,
                points=points,
            )
            return {"backend": "qdrant", "vectors": len(points)}

        for chunk in embedded_chunks:
            point_id = self.generate_point_id(chunk["chunk_id"])
            self.points[point_id] = {
                "vector": chunk["vector"],
                "payload": {
                    "chunk_id": chunk["chunk_id"],
                    "chunk_index": chunk["chunk_index"],
                    "title": chunk["title"],
                    "url": chunk["url"],
                    "text": chunk["text"],
                    "hash": chunk["hash"],
                },
            }

        return {"backend": "memory", "vectors": len(embedded_chunks)}

    def search(self, query_vector, limit=5):
        if self.client is not None:
            try:
                if hasattr(self.client, "search"):
                    results = self.client.search(
                        collection_name=self.collection,
                        query_vector=query_vector,
                        limit=limit,
                    )
                else:
                    results = self.client.query_points(
                        collection_name=self.collection,
                        query=query_vector,
                        limit=limit,
                    ).points

                return [
                    {
                        "id": result.id,
                        "score": result.score,
                        "payload": result.payload,
                    }
                    for result in results
                ]
            except Exception:
                pass

        def cosine(left, right):
            if not left or not right:
                return 0
            size = min(len(left), len(right))
            return sum(left[i] * right[i] for i in range(size))

        results = []
        for point_id, point in self.points.items():
            results.append({
                "id": point_id,
                "score": cosine(query_vector, point["vector"]),
                "payload": point["payload"],
            })

        results.sort(key=lambda item: item["score"], reverse=True)
        return results[:limit]

    def delete_page(self, page_hash):
        if self.client is not None:
            try:
                self.client.delete(
                    collection_name=self.collection,
                    points_selector=Filter(
                        must=[
                            FieldCondition(
                                key="hash",
                                match=MatchValue(value=page_hash),
                            )
                        ]
                    ),
                )
            except Exception:
                pass

            return None

        self.points = {
            point_id: point
            for point_id, point in self.points.items()
            if point["payload"].get("hash") != page_hash
        }

    def count(self):
        if self.client is not None:
            try:
                return self.client.count(
                    collection_name=self.collection,
                    exact=True,
                ).count
            except Exception:
                return 0

        return len(self.points)

    def delete_collection(self):
        if self.client is not None:
            try:
                self.client.delete_collection(self.collection)
            except Exception:
                pass

        self.points.clear()

    def recreate(self, vector_size=None):
        if vector_size is not None:
            self.vector_size = vector_size

        self.delete_collection()
        self.create_collection()

    def status(self):
        return {
            "backend": self.backend,
            "collection": self.collection,
            "dimension": self.vector_size,
            "vectors": self.count(),
        }


vector_store = VectorStore()
