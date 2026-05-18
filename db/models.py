"""Modèles SQLAlchemy async — tables jobs, job_analyses et cv_documents."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, JSON, String, Text, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Job(Base):
    __tablename__ = "jobs"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    source: Mapped[str] = mapped_column(
        String(50), nullable=False,
        comment="rss | france_travail | bonne_alternance | wttj | jobteaser",
    )
    title: Mapped[str] = mapped_column(String(300), nullable=False)
    company: Mapped[str] = mapped_column(String(200), nullable=False)
    location: Mapped[str | None] = mapped_column(String(200), nullable=True)
    url: Mapped[str] = mapped_column(String(500), unique=True, nullable=False)
    raw_description: Mapped[str | None] = mapped_column(Text, nullable=True)
    extracted_skills: Mapped[list[Any]] = mapped_column(JSON, default=list)
    contract_type: Mapped[str] = mapped_column(String(50), default="alternance")
    posted_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    scraped_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    is_processed: Mapped[bool] = mapped_column(Boolean, default=False)

    analyses: Mapped[list[JobAnalysis]] = relationship(
        "JobAnalysis", back_populates="job", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Job {self.title} @ {self.company}>"


class JobAnalysis(Base):
    __tablename__ = "job_analyses"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    job_id: Mapped[str] = mapped_column(String(36), ForeignKey("jobs.id"), nullable=False)
    match_score: Mapped[float] = mapped_column(Float, nullable=False)
    matching_skills: Mapped[list[Any]] = mapped_column(JSON, default=list)
    missing_skills: Mapped[list[Any]] = mapped_column(JSON, default=list)
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    roadmap: Mapped[str | None] = mapped_column(Text, nullable=True)
    cover_letter: Mapped[str | None] = mapped_column(Text, nullable=True)
    adapted_cv_path: Mapped[str | None] = mapped_column(
        String(500), nullable=True,
        comment="Path to generated LaTeX CV in data/cv/adapted/",
    )
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    job: Mapped[Job] = relationship("Job", back_populates="analyses")

    def __repr__(self) -> str:
        return f"<JobAnalysis score={self.match_score:.1f} job_id={self.job_id}>"


class CVDocument(Base):
    __tablename__ = "cv_documents"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    filename: Mapped[str] = mapped_column(String(300), nullable=False)
    chunk_id: Mapped[str] = mapped_column(
        String(200), nullable=False, comment="ChromaDB chunk ID"
    )
    content: Mapped[str] = mapped_column(Text, nullable=False)
    doc_type: Mapped[str] = mapped_column(
        String(50), nullable=False,
        comment="cv | project | experience | certification | methodology | profile",
    )
    source_path: Mapped[str | None] = mapped_column(
        String(500), nullable=True, comment="Original file path in data/"
    )
    ingested_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    def __repr__(self) -> str:
        return f"<CVDocument {self.doc_type}:{self.filename}>"
