"""Ingestion et embedding de documents dans ChromaDB + SQLite."""

import asyncio
from functools import lru_cache
from pathlib import Path

import chromadb
from chromadb.config import Settings as ChromaSettings
from loguru import logger
from sentence_transformers import SentenceTransformer

from config import settings
from db import AsyncSessionLocal
from db.models import CVDocument
from rag import Document
from rag.chunker import CVChunker, Chunk

EMBED_MODEL_NAME = "all-MiniLM-L6-v2"
CHROMA_COLLECTION = "jsa_documents"

DOC_TYPE_MAP = {
    ".tex": "cv",
    ".pdf": "cv",
}

PATH_TYPE_MAP = {
    "cv/master": "cv",
    "cv/methodology": "methodology",
    "projects": "project",
    "experiences": "experience",
    "certifications": "certification",
    "profile": "profile",
    "cover_letters": "cover_letter",
}


@lru_cache(maxsize=1)
def get_embed_model() -> SentenceTransformer:
    """Charge le modèle d'embedding — mis en cache après le premier appel."""
    logger.info(f"Loading embedding model: {EMBED_MODEL_NAME}")
    return SentenceTransformer(EMBED_MODEL_NAME)


def get_chroma_client() -> chromadb.PersistentClient:
    return chromadb.PersistentClient(
        path=str(settings.chroma_dir_path),
        settings=ChromaSettings(anonymized_telemetry=False),
    )


def get_collection(client: chromadb.PersistentClient):
    return client.get_or_create_collection(
        name=CHROMA_COLLECTION,
        metadata={"hnsw:space": "cosine"},
    )


def _infer_doc_type(file_path: Path) -> str:
    """Déduit le doc_type depuis l'emplacement ou l'extension du fichier."""
    path_str = str(file_path).replace("\\", "/")
    for key, dtype in PATH_TYPE_MAP.items():
        if key in path_str:
            return dtype
    return DOC_TYPE_MAP.get(file_path.suffix.lower(), "other")


async def ingest_documents(
    file_paths: list[Path],
    doc_type: str | None = None,
    force_reingest: bool = False,
) -> int:
    """
    Pipeline d'ingestion complet : lecture → chunking → embedding → stockage ChromaDB + SQLite.
    Retourne le nombre de chunks ingérés.
    """
    chunker = CVChunker()
    client = get_chroma_client()
    collection = get_collection(client)
    model = get_embed_model()
    total = 0

    for file_path in file_paths:
        dtype = doc_type or _infer_doc_type(file_path)
        logger.info(f"Ingesting {file_path.name} as doc_type={dtype}")

        if not force_reingest:
            existing = collection.get(
                where={"source": str(file_path)},
                limit=1,
            )
            if existing["ids"]:
                logger.info(f"Skipping {file_path.name} — already ingested")
                continue

        try:
            chunks: list[Chunk] = chunker.chunk_file(file_path, dtype)
        except Exception as e:
            logger.error(f"Failed to chunk {file_path}: {e}")
            continue

        if not chunks:
            continue

        texts = [c.content for c in chunks]
        embeddings = model.encode(texts, show_progress_bar=False).tolist()

        ids = [c.chunk_id for c in chunks]
        metadatas = [
            {**c.metadata, "source": str(file_path), "doc_type": dtype}
            for c in chunks
        ]

        collection.upsert(
            documents=texts,
            embeddings=embeddings,
            ids=ids,
            metadatas=metadatas,
        )

        async with AsyncSessionLocal() as session:
            for chunk, chunk_id in zip(chunks, ids):
                cv_doc = CVDocument(
                    filename=file_path.name,
                    chunk_id=chunk_id,
                    content=chunk.content,
                    doc_type=dtype,
                    source_path=str(file_path),
                )
                session.add(cv_doc)
            await session.commit()

        total += len(chunks)
        logger.info(f"Ingested {len(chunks)} chunks from {file_path.name}")

    return total


async def ingest_all_data_dir() -> int:
    """Ingère tous les fichiers supportés depuis le répertoire data/."""
    data_dir = settings.data_dir
    supported_extensions = {".md", ".tex", ".pdf", ".txt"}
    excluded_dirs = {"chroma_db", "jobs_cache", "adapted", "cover_letters"}

    files = []
    for ext in supported_extensions:
        for f in data_dir.rglob(f"*{ext}"):
            if not any(excl in f.parts for excl in excluded_dirs):
                if f.stat().st_size > 0:
                    files.append(f)

    logger.info(f"Found {len(files)} files to ingest in data/")
    return await ingest_documents(files)
