from typing import List

try:
    from qdrant_client import QdrantClient
    from qdrant_client.models import PointStruct, VectorParams, Distance
except Exception:
    QdrantClient = None


class DocumentStore:
    """Manages documents either in Qdrant (when available) or an in-memory list."""

    def __init__(self, collection_name: str = "demo_collection", vector_size: int = 128):
        self.collection_name = collection_name
        self.docs_memory: List[str] = []
        self.using_qdrant = False

        if QdrantClient is not None:
            try:
                self.qdrant = QdrantClient("http://localhost:6333")
                self.qdrant.recreate_collection(
                    collection_name=self.collection_name,
                    vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE),
                )
                self.using_qdrant = True
            except Exception:
                self.qdrant = None
                self.using_qdrant = False
        else:
            self.qdrant = None
            self.using_qdrant = False

    def add(self, text: str, vector: List[float]):
        doc_id = len(self.docs_memory)
        payload = {"text": text}

        if self.using_qdrant:
            self.qdrant.upsert(
                collection_name=self.collection_name,
                points=[PointStruct(id=doc_id, vector=vector, payload=payload)],
            )
        else:
            self.docs_memory.append(text)

        return doc_id

    def search(self, query_vector: List[float], query_text: str, limit: int = 2):
        results: List[str] = []
        if self.using_qdrant:
            hits = self.qdrant.search(collection_name=self.collection_name, query_vector=query_vector, limit=limit)
            for hit in hits:
                results.append(hit.payload.get("text"))
        else:
            for doc in self.docs_memory:
                if query_text.lower() in doc.lower():
                    results.append(doc)
            if not results and self.docs_memory:
                results = [self.docs_memory[0]]

        return results

    def status(self):
        return {"qdrant_ready": self.using_qdrant, "in_memory_docs_count": len(self.docs_memory)}
