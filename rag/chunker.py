"""Découpage de documents CV/projet en chunks pour l'ingestion RAG."""

import re
from dataclasses import dataclass
from pathlib import Path

import pdfplumber
import pymupdf
from loguru import logger


@dataclass
class Chunk:
    content: str
    metadata: dict
    chunk_id: str


class CVChunker:
    """
    Splits CV documents by section using regex headers.
    Detects: FORMATION, EXPÉRIENCE, PROJETS, COMPÉTENCES,
             CERTIFICATIONS, ACTIVITÉS, LANGUES
    Also handles plain text and LaTeX .tex files.
    """

    SECTION_PATTERN = re.compile(
        r"(?:^|\n)(?:#{1,3}\s*)?("
        r"FORMATION|EXPÉRIENCE|EXPERIENCE|PROJETS|PROJECTS|"
        r"COMPÉTENCES|COMPETENCES|CERTIFICATIONS|"
        r"ACTIVITÉS|ACTIVITES|LANGUES|LANGUAGES|"
        r"PROFIL|PROFILE|SKILLS|EDUCATION"
        r")[\s:]*",
        re.IGNORECASE | re.MULTILINE,
    )

    def chunk_file(self, file_path: Path, doc_type: str) -> list[Chunk]:
        """Auto-détecte le type de fichier et dispatche vers le bon chunker."""
        suffix = file_path.suffix.lower()
        if suffix == ".pdf":
            text = self._read_pdf(file_path)
        elif suffix in (".tex", ".md", ".txt"):
            text = file_path.read_text(encoding="utf-8")
        else:
            raise ValueError(f"Unsupported file type: {suffix}")

        if doc_type == "cv":
            return self._chunk_by_sections(text, file_path, doc_type)
        else:
            return self._chunk_by_paragraphs(text, file_path, doc_type)

    def _read_pdf(self, path: Path) -> str:
        """pdfplumber pour les PDFs texte, pymupdf en fallback."""
        try:
            with pdfplumber.open(path) as pdf:
                return "\n".join(p.extract_text() or "" for p in pdf.pages)
        except Exception:
            doc = pymupdf.open(str(path))
            return "\n".join(page.get_text() for page in doc)

    def _chunk_by_sections(
        self, text: str, path: Path, doc_type: str
    ) -> list[Chunk]:
        """Découpe sur les headers de section — chaque section = un chunk."""
        splits = self.SECTION_PATTERN.split(text)
        chunks = []
        if splits[0].strip():
            chunks.append(
                Chunk(
                    content=splits[0].strip(),
                    metadata={"section": "header", "source": str(path)},
                    chunk_id=f"{path.stem}_header",
                )
            )
        for i in range(1, len(splits) - 1, 2):
            header = splits[i].strip()
            content = splits[i + 1].strip() if i + 1 < len(splits) else ""
            if content:
                chunks.append(
                    Chunk(
                        content=f"{header}\n{content}",
                        metadata={
                            "section": header.lower(),
                            "source": str(path),
                            "doc_type": doc_type,
                        },
                        chunk_id=f"{path.stem}_{header.lower()}",
                    )
                )
        return chunks

    def _chunk_by_paragraphs(
        self,
        text: str,
        path: Path,
        doc_type: str,
        overlap_sentences: int = 2,
    ) -> list[Chunk]:
        """Découpe par double newline avec overlap de phrases."""
        paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
        chunks = []
        for idx, para in enumerate(paragraphs):
            if len(para) < 30:
                continue
            prefix = ""
            if idx > 0 and overlap_sentences:
                prev = paragraphs[idx - 1]
                sentences = prev.split(". ")
                prefix = ". ".join(sentences[-overlap_sentences:]) + " "
            chunks.append(
                Chunk(
                    content=(prefix + para).strip(),
                    metadata={
                        "paragraph_idx": idx,
                        "source": str(path),
                        "doc_type": doc_type,
                    },
                    chunk_id=f"{path.stem}_p{idx}",
                )
            )
        return chunks


class ProjectChunker(CVChunker):
    """Alias avec chunking par paragraphes par défaut pour les projets."""

    def chunk_file(self, file_path: Path, doc_type: str = "project") -> list[Chunk]:
        return super().chunk_file(file_path, doc_type)
