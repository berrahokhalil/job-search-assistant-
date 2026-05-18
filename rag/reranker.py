"""Cross-encoder reranker + RAGPipeline — point d'entrée principal pour les agents."""

from functools import lru_cache

from loguru import logger

from rag import Document
from rag.pipeline import HybridRetriever

RERANK_MODEL_NAME = "cross-encoder/ms-marco-MiniLM-L6-v2"


@lru_cache(maxsize=1)
def get_rerank_model():
    """Charge le cross-encoder (~80 MB) — mis en cache après le premier appel."""
    from sentence_transformers import CrossEncoder

    logger.info(f"Loading rerank model: {RERANK_MODEL_NAME}")
    return CrossEncoder(RERANK_MODEL_NAME)


class CrossEncoderReranker:
    """Re-score les documents via un cross-encoder pour une meilleure précision."""

    def rerank(
        self,
        query: str,
        documents: list[Document],
        top_n: int = 3,
    ) -> list[Document]:
        if not documents:
            return []

        model = get_rerank_model()
        pairs = [(query, doc.content) for doc in documents]

        try:
            scores = model.predict(pairs)
        except Exception as e:
            logger.warning(f"Reranker failed: {e}. Returning original order.")
            return documents[:top_n]

        scored = sorted(
            zip(scores, documents),
            key=lambda x: x[0],
            reverse=True,
        )
        result = []
        for score, doc in scored[:top_n]:
            doc.score = float(score)
            result.append(doc)
        return result


class RAGPipeline:
    """
    Pipeline RAG complet : HybridRetriever → CrossEncoderReranker.
    Point d'entrée principal pour tous les agents.
    """

    def __init__(self):
        self._retriever = HybridRetriever()
        self._reranker = CrossEncoderReranker()

    async def query(
        self,
        query_text: str,
        doc_type_filter: str | None = None,
        top_n: int = 3,
        retrieval_k: int = 10,
    ) -> list[Document]:
        """
        Retrieve et rerank les documents pour une requête.
        doc_type_filter options: cv | project | experience |
                                 certification | methodology | profile
        """
        candidates = await self._retriever.retrieve(
            query=query_text,
            k=retrieval_k,
            doc_type_filter=doc_type_filter,
        )

        if not candidates:
            logger.warning(f"No candidates found for query: {query_text[:50]}")
            return []

        return self._reranker.rerank(query_text, candidates, top_n=top_n)

    async def query_profile(self, skill: str) -> list[Document]:
        """Recherche dans CV + expériences + projets."""
        return await self.query(
            query_text=skill,
            doc_type_filter=None,
            top_n=5,
        )

    async def query_methodology(self, context: str) -> list[Document]:
        """Récupère la méthodologie de candidature."""
        return await self.query(
            query_text=context,
            doc_type_filter="methodology",
            top_n=2,
        )
