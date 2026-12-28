import hashlib
import logging
import uuid
from dataclasses import dataclass

from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    FieldCondition,
    Filter,
    Fusion,
    FusionQuery,
    MatchValue,
    PayloadSchemaType,
    PointStruct,
    Prefetch,
    SparseVector,
    SparseVectorParams,
    VectorParams,
)

from backend.rag.config import settings
from backend.rag.embedder import TextEmbedder, get_shared_embedder
from backend.rag.sparse import compute_sparse_vector

logger = logging.getLogger(__name__)

DENSE_VECTOR_NAME = "dense"
SPARSE_VECTOR_NAME = "sparse"


@dataclass
class DocumentChunk:
    text: str
    source: str
    tenant_id: str
    title: str = ""
    category: str = ""
    doc_id: str = ""


class QdrantRAGStore:
    """Store Qdrant hybride (DZiriBERT dense + mots-clés sparse BM25-like) multi-tenant."""

    def __init__(
        self,
        embedder: TextEmbedder | None = None,
        client: QdrantClient | None = None,
    ) -> None:
        if client is not None:
            self.client = client
        elif settings.qdrant_url:
            self.client = QdrantClient(
                url=settings.qdrant_url,
                api_key=settings.qdrant_api_key,
            )
        else:
            self.client = QdrantClient(path=settings.qdrant_path)

        self.embedder: TextEmbedder = embedder or get_shared_embedder()
        self.vector_size = getattr(self.embedder, "dimension", 768)
        self._ensure_collection()

    def _ensure_collection(self) -> None:
        existing = [c.name for c in self.client.get_collections().collections]
        if settings.collection_name not in existing:
            # Ensure actual model dimension is known before creating the collection
            if hasattr(self.embedder, "encode") and self.vector_size <= 0:
                sample = self.embedder.encode(["dimension probe"])
                self.vector_size = len(sample[0])
            self.client.create_collection(
                collection_name=settings.collection_name,
                vectors_config={
                    DENSE_VECTOR_NAME: VectorParams(
                        size=self.vector_size,
                        distance=Distance.COSINE,
                    )
                },
                sparse_vectors_config={
                    SPARSE_VECTOR_NAME: SparseVectorParams()
                },
            )
            logger.info(
                "Created hybrid Qdrant collection '%s' (dense=%d + sparse).",
                settings.collection_name,
                self.vector_size,
            )
        else:
            info = self.client.get_collection(settings.collection_name)
            vectors_cfg = info.config.params.vectors
            if isinstance(vectors_cfg, dict) and DENSE_VECTOR_NAME in vectors_cfg:
                existing_size = int(vectors_cfg[DENSE_VECTOR_NAME].size)
                if existing_size != self.vector_size:
                    raise ValueError(
                        f"Dimension mismatch on Qdrant collection '{settings.collection_name}': "
                        f"existing={existing_size}, current embedder ({getattr(self.embedder, 'model_name', 'custom')})={self.vector_size}. "
                        "Change COLLECTION_NAME or re-index with the new model."
                    )

        # Payload index on tenant_id for fast, strict white-label filtering
        try:
            self.client.create_payload_index(
                collection_name=settings.collection_name,
                field_name="tenant_id",
                field_schema=PayloadSchemaType.KEYWORD,
            )
        except Exception:
            # Local/embedded Qdrant or already indexed fields may safely ignore this
            pass

    @staticmethod
    def _build_point_id(chunk: DocumentChunk) -> str:
        text_hash = hashlib.sha256(chunk.text.encode("utf-8")).hexdigest()[:16]
        return str(
            uuid.uuid5(
                uuid.NAMESPACE_DNS,
                f"{chunk.tenant_id.upper()}:{chunk.source}:{chunk.doc_id}:{text_hash}",
            )
        )

    def upsert_chunks(self, chunks: list[DocumentChunk], batch_size: int = 32) -> int:
        if not chunks:
            return 0

        total = 0
        seen_ids: set[str] = set()
        deduped: list[tuple[str, DocumentChunk]] = []
        for chunk in chunks:
            point_id = self._build_point_id(chunk)
            if point_id in seen_ids:
                continue
            seen_ids.add(point_id)
            deduped.append((point_id, chunk))

        for i in range(0, len(deduped), batch_size):
            batch = deduped[i : i + batch_size]
            vectors = self.embedder.encode([c.text for _, c in batch])
            points = []
            for (point_id, chunk), dense_vec in zip(batch, vectors):
                sparse_idx, sparse_val = compute_sparse_vector(
                    f"{chunk.title} {chunk.category} {chunk.text}"
                )
                vector_payload: dict = {DENSE_VECTOR_NAME: dense_vec}
                if sparse_idx:
                    vector_payload[SPARSE_VECTOR_NAME] = SparseVector(
                        indices=sparse_idx,
                        values=sparse_val,
                    )
                points.append(
                    PointStruct(
                        id=point_id,
                        vector=vector_payload,
                        payload={
                            "text": chunk.text,
                            "tenant_id": chunk.tenant_id.upper(),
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
        tenant_filter = Filter(
            must=[
                FieldCondition(
                    key="tenant_id",
                    match=MatchValue(value=tenant_id.upper()),
                )
            ]
        )

        dense_vec = self.embedder.encode([query])[0]
        sparse_idx, sparse_val = compute_sparse_vector(query)

        if settings.enable_hybrid_search and sparse_idx:
            prefetch_limit = max(top_k * 3, 12)
            results = self.client.query_points(
                collection_name=settings.collection_name,
                prefetch=[
                    Prefetch(
                        query=dense_vec,
                        using=DENSE_VECTOR_NAME,
                        filter=tenant_filter,
                        limit=prefetch_limit,
                    ),
                    Prefetch(
                        query=SparseVector(indices=sparse_idx, values=sparse_val),
                        using=SPARSE_VECTOR_NAME,
                        filter=tenant_filter,
                        limit=prefetch_limit,
                    ),
                ],
                query=FusionQuery(fusion=Fusion.RRF),
                limit=top_k,
                score_threshold=threshold,
            )
            retrieval_mode = "hybrid"
        else:
            results = self.client.query_points(
                collection_name=settings.collection_name,
                query=dense_vec,
                using=DENSE_VECTOR_NAME,
                query_filter=tenant_filter,
                limit=top_k,
                score_threshold=threshold,
            )
            retrieval_mode = "dense"

        return [
            {
                "score": round(float(hit.score), 4),
                "text": hit.payload.get("text", ""),
                "source": hit.payload.get("source", ""),
                "title": hit.payload.get("title", ""),
                "category": hit.payload.get("category", ""),
                "retrieval": retrieval_mode,
            }
            for hit in results.points
        ]
