import hashlib
import uuid
from dataclasses import dataclass
from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    FieldCondition,
    Filter,
    MatchValue,
    PointStruct,
    VectorParams,
)
from sentence_transformers import SentenceTransformer

from backend.rag.config import settings


@dataclass
class DocumentChunk:
    text: str
    source: str
    tenant_id: str
    title: str = ""
    category: str = ""
    doc_id: str = ""


class QdrantRAGStore:
    """Qdrant vector store with strict multi-tenant filtering (FR / Arabic / Darija)."""

    def __init__(self) -> None:
        if settings.qdrant_url:
            self.client = QdrantClient(
                url=settings.qdrant_url,
                api_key=settings.qdrant_api_key,
            )
        else:
            self.client = QdrantClient(path=settings.qdrant_path)

        self.embedder = SentenceTransformer(settings.embedding_model)
        self.vector_size = self.embedder.get_embedding_dimension()
        self._ensure_collection()

    def _ensure_collection(self) -> None:
        existing = [c.name for c in self.client.get_collections().collections]
        if settings.collection_name not in existing:
            self.client.create_collection(
                collection_name=settings.collection_name,
                vectors_config=VectorParams(
                    size=self.vector_size,
                    distance=Distance.COSINE,
                ),
            )

    def upsert_chunks(self, chunks: list[DocumentChunk], batch_size: int = 32) -> int:
        if not chunks:
            return 0

        total = 0
        for i in range(0, len(chunks), batch_size):
            batch = chunks[i : i + batch_size]
            vectors = self.embedder.encode(
                [c.text for c in batch],
                normalize_embeddings=True,
                show_progress_bar=False,
            )
            points = []
            for chunk, vec in zip(batch, vectors):
                text_hash = hashlib.sha256(chunk.text.encode("utf-8")).hexdigest()[:16]
                point_id = str(
                    uuid.uuid5(
                        uuid.NAMESPACE_DNS,
                        f"{chunk.tenant_id}:{chunk.source}:{chunk.doc_id}:{text_hash}",
                    )
                )
                points.append(
                    PointStruct(
                        id=point_id,
                        vector=vec.tolist(),
                        payload={
                            "text": chunk.text,
                            "tenant_id": chunk.tenant_id,
                            "source": chunk.source,
                            "title": chunk.title,
                            "category": chunk.category,
                            "doc_id": chunk.doc_id,
                        },
                    )
                )
            self.client.upsert(collection_name=settings.collection_name, points=points)
            total += len(points)
        return total

    def search(
        self,
        query: str,
        tenant_id: str,
        top_k: int = 4,
        score_threshold: float | None = None,
    ) -> list[dict]:
        threshold = settings.score_threshold if score_threshold is None else score_threshold
        query_vec = self.embedder.encode(
            query, normalize_embeddings=True, show_progress_bar=False
        ).tolist()

        results = self.client.query_points(
            collection_name=settings.collection_name,
            query=query_vec,
            query_filter=Filter(
                must=[
                    FieldCondition(
                        key="tenant_id",
                        match=MatchValue(value=tenant_id),
                    )
                ]
            ),
            limit=top_k,
            score_threshold=threshold,
        )

        return [
            {
                "score": round(float(hit.score), 4),
                "text": hit.payload.get("text", ""),
                "source": hit.payload.get("source", ""),
                "title": hit.payload.get("title", ""),
                "category": hit.payload.get("category", ""),
            }
            for hit in results.points
        ]
