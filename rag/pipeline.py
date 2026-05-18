"""Hybrid retrieval : ChromaDB dense + BM25 sparse avec Reciprocal Rank Fusion."""

import asyncio
import time

from loguru import logger
from rank_bm25 import BM25Okapi

from rag import BaseRetriever, Document
from rag.embedder import get_chroma_client, get_collection, get_embed_model

BM25_REFRESH_SECONDS = 600  # rafraîchit le corpus toutes les 10 minutes


class DenseRetriever(BaseRetriever):
    """Retrieval par similarité cosinus via ChromaDB."""

    async def retrieve(self, query: str, k: int = 20) -> list[Document]:
        model = get_embed_model()
        query_embedding = model.encode([query])[0].tolist()
        client = get_chroma_client()
        collection = get_collection(client)

        count = collection.count()
        if count == 0:
            return []

        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=min(k, count),
            include=["documents", "metadatas", "distances"],
        )

        docs = []
        for text, meta, dist in zip(
            results["documents"][0],
            results["metadatas"][0],
            results["distances"][0],
        ):
            score = 1.0 - dist  # cosine distance → similarity
            docs.append(
                Document(
                    content=text,
                    metadata=meta,
                    score=score,
                    doc_type=meta.get("doc_type", ""),
                    source=meta.get("source", ""),
                )
            )
        return docs


class BM25Retriever(BaseRetriever):
    """Retrieval BM25 sparse avec cache du corpus en mémoire."""

    _corpus: list[str] = []
    _metadata: list[dict] = []
    _bm25: BM25Okapi | None = None
    _last_refresh: float = 0.0

    def _refresh_corpus(self) -> None:
        """Reconstruit l'index BM25 depuis ChromaDB."""
        now = time.time()
        if self._bm25 and (now - self._last_refresh) < BM25_REFRESH_SECONDS:
            return

        client = get_chroma_client()
        collection = get_collection(client)
        count = collection.count()
        if count == 0:
            return

        results = collection.get(
            limit=count,
            include=["documents", "metadatas"],
        )
        self._corpus = results["documents"]
        self._metadata = results["metadatas"]
        tokenized = [doc.lower().split() for doc in self._corpus]
        self._bm25 = BM25Okapi(tokenized)
        self._last_refresh = now
        logger.debug(f"BM25 index refreshed — {count} documents")

    async def retrieve(self, query: str, k: int = 20) -> list[Document]:
        self._refresh_corpus()
        if not self._bm25 or not self._corpus:
            return []

        scores = self._bm25.get_scores(query.lower().split())
        top_indices = sorted(
            range(len(scores)), key=lambda i: scores[i], reverse=True
        )[:k]

        return [
            Document(
                content=self._corpus[i],
                metadata=self._metadata[i],
                score=float(scores[i]),
                doc_type=self._metadata[i].get("doc_type", ""),
                source=self._metadata[i].get("source", ""),
            )
            for i in top_indices
            if scores[i] > 0
        ]


def reciprocal_rank_fusion(
    dense_docs: list[Document],
    sparse_docs: list[Document],
    k: int = 60,
) -> list[Document]:
    """
    Combine les résultats dense + sparse via Reciprocal Rank Fusion.
    RRF score = 1/(k + rank_dense) + 1/(k + rank_sparse)
    """
    scores: dict[str, float] = {}
    doc_map: dict[str, Document] = {}

    for rank, doc in enumerate(dense_docs):
        key = doc.content[:100]
        scores[key] = scores.get(key, 0) + 1 / (k + rank + 1)
        doc_map[key] = doc

    for rank, doc in enumerate(sparse_docs):
        key = doc.content[:100]
        scores[key] = scores.get(key, 0) + 1 / (k + rank + 1)
        if key not in doc_map:
            doc_map[key] = doc

    sorted_keys = sorted(scores.keys(), key=lambda x: scores[x], reverse=True)
    fused = []
    for key in sorted_keys:
        doc = doc_map[key]
        doc.score = scores[key]
        fused.append(doc)
    return fused


class HybridRetriever(BaseRetriever):
    """
    Retrieval dense (ChromaDB) + sparse (BM25) avec fusion RRF.
    Supporte le filtrage par doc_type.
    """

    def __init__(self):
        self._dense = DenseRetriever()
        self._sparse = BM25Retriever()

    async def retrieve(
        self,
        query: str,
        k: int = 5,
        doc_type_filter: str | None = None,
    ) -> list[Document]:
        dense_docs, sparse_docs = await asyncio.gather(
            self._dense.retrieve(query, k=20),
            self._sparse.retrieve(query, k=20),
        )

        if doc_type_filter:
            dense_docs = [d for d in dense_docs if d.doc_type == doc_type_filter]
            sparse_docs = [d for d in sparse_docs if d.doc_type == doc_type_filter]

        fused = reciprocal_rank_fusion(dense_docs, sparse_docs)
        return fused[:k]
