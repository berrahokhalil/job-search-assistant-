"""Package rag — pipeline RAG hybride (ChromaDB + BM25) avec reranking cross-encoder."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass
class Document:
    """Unified document representation across all retrievers."""

    content: str
    metadata: dict = field(default_factory=dict)
    score: float = 0.0
    doc_type: str = ""
    source: str = ""

    def __repr__(self) -> str:
        return f"<Document type={self.doc_type} score={self.score:.3f} src={self.source}>"


class BaseRetriever(ABC):
    """Abstract base class for all retrievers."""

    @abstractmethod
    async def retrieve(self, query: str, k: int = 5) -> list[Document]:
        """Retrieve top-k documents for a given query."""
        ...
