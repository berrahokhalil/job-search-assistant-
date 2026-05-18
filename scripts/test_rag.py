"""Validation rapide du pipeline RAG : ingestion + retrieval + reranking."""

import asyncio

from rag.embedder import ingest_all_data_dir
from rag.reranker import RAGPipeline


async def main() -> None:
    print("Step 1: Ingesting data/ directory...")
    total = await ingest_all_data_dir()
    print(f"  -> {total} chunks ingested")

    print("\nStep 2: Testing RAG query...")
    rag = RAGPipeline()
    results = await rag.query("Python machine learning experience")
    for i, doc in enumerate(results, 1):
        print(f"  [{i}] score={doc.score:.3f} type={doc.doc_type}")
        print(f"       {doc.content[:100]}...")

    print("\nStep 3: Testing methodology retrieval...")
    method_docs = await rag.query_methodology("cover letter structure")
    print(f"  -> {len(method_docs)} methodology docs retrieved")

    print("\nRAG pipeline OK")


if __name__ == "__main__":
    asyncio.run(main())
