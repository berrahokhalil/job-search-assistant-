"""Backend FastAPI — expose les endpoints REST du job search assistant."""

from __future__ import annotations

import uuid
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import BackgroundTasks, Depends, FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger
from pydantic import BaseModel
from sqlalchemy import desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from agents.orchestrator import run_pipeline
from config import settings
from db import AsyncSessionLocal, init_db
from db.models import Job, JobAnalysis
from rag.embedder import ingest_documents

# ── In-memory search status store ────────────────────────────────────────────
search_store: dict[str, dict] = {}


# ── Lifespan ──────────────────────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialise la DB au démarrage."""
    logger.info("Starting Job Search Assistant API...")
    await init_db()
    yield
    logger.info("Shutting down...")


app = FastAPI(
    title="Job Search Assistant API",
    description="Multi-agent alternance job search with RAG",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Pydantic schemas ──────────────────────────────────────────────────────────
class SearchRequest(BaseModel):
    query: str = "data scientist alternance"
    max_jobs: int = 20
    min_score: float = 0.0


class SearchStatus(BaseModel):
    search_id: str
    status: str  # pending | running | done | error
    job_count: int = 0
    message: str = ""


class JobSummary(BaseModel):
    id: str
    title: str
    company: str
    location: str
    source: str
    match_score: float | None
    summary: str | None


class JobDetail(BaseModel):
    id: str
    title: str
    company: str
    location: str
    url: str
    source: str
    raw_description: str | None
    match_score: float | None
    matching_skills: list[str]
    missing_skills: list[str]
    summary: str | None
    roadmap: str | None
    cover_letter: str | None


# ── DB dependency ─────────────────────────────────────────────────────────────
async def get_db():
    """Dépendance FastAPI — session async sans gestion commit/rollback explicite."""
    async with AsyncSessionLocal() as session:
        yield session


# ── Background pipeline runner ────────────────────────────────────────────────
async def _run_pipeline_background(search_id: str, query: str, max_jobs: int) -> None:
    """Lance le pipeline multi-agents en arrière-plan et met à jour le store."""
    search_store[search_id]["status"] = "running"
    try:
        final_state = await run_pipeline(
            search_query=query,
            thread_id=search_id,
        )
        count = len(final_state.get("match_results", []))
        search_store[search_id].update({
            "status": "done",
            "job_count": count,
            "message": f"{count} offres analysees",
            "errors": final_state.get("errors", []),
        })
    except Exception as e:
        logger.error(f"Pipeline error: {e}")
        search_store[search_id].update({
            "status": "error",
            "message": str(e),
        })


# ── Endpoints ─────────────────────────────────────────────────────────────────

@app.get("/health")
async def health():
    """Vérifie que l'API est opérationnelle."""
    return {"status": "ok", "version": "1.0.0"}


@app.post("/api/search", response_model=SearchStatus)
async def start_search(req: SearchRequest, background_tasks: BackgroundTasks):
    """Déclenche le pipeline multi-agents complet en arrière-plan."""
    search_id = str(uuid.uuid4())
    search_store[search_id] = {
        "status": "pending",
        "job_count": 0,
        "message": "Pipeline en attente...",
    }
    background_tasks.add_task(
        _run_pipeline_background, search_id, req.query, req.max_jobs
    )
    return SearchStatus(search_id=search_id, status="pending", message="Pipeline demarre")


@app.get("/api/search/{search_id}/status", response_model=SearchStatus)
async def get_search_status(search_id: str):
    """Interroge l'état d'avancement du pipeline."""
    if search_id not in search_store:
        raise HTTPException(404, "Search ID not found")
    s = search_store[search_id]
    return SearchStatus(
        search_id=search_id,
        status=s["status"],
        job_count=s.get("job_count", 0),
        message=s.get("message", ""),
    )


@app.get("/api/jobs", response_model=list[JobSummary])
async def list_jobs(
    min_score: float = 0.0,
    limit: int = 50,
    offset: int = 0,
    db: AsyncSession = Depends(get_db),
):
    """Liste toutes les offres avec leur score de matching."""
    result = await db.execute(
        select(Job, JobAnalysis)
        .outerjoin(JobAnalysis, Job.id == JobAnalysis.job_id)
        .where(JobAnalysis.match_score >= min_score if min_score > 0
               else JobAnalysis.match_score >= 0)
        .order_by(desc(JobAnalysis.match_score))
        .offset(offset)
        .limit(limit)
    )
    rows = result.fetchall()

    if not rows:
        result2 = await db.execute(
            select(Job).order_by(desc(Job.scraped_at)).limit(limit)
        )
        return [
            JobSummary(
                id=j.id, title=j.title, company=j.company,
                location=j.location or "", source=j.source,
                match_score=None, summary=None,
            )
            for j in result2.scalars()
        ]

    return [
        JobSummary(
            id=job.id, title=job.title, company=job.company,
            location=job.location or "", source=job.source,
            match_score=analysis.match_score if analysis else None,
            summary=analysis.summary if analysis else None,
        )
        for job, analysis in rows
    ]


@app.get("/api/jobs/{job_id}", response_model=JobDetail)
async def get_job(job_id: str, db: AsyncSession = Depends(get_db)):
    """Retourne le détail complet d'une offre avec son analyse."""
    job = await db.get(Job, job_id)
    if not job:
        raise HTTPException(404, "Job not found")

    result = await db.execute(
        select(JobAnalysis).where(JobAnalysis.job_id == job_id)
    )
    analysis = result.scalar_one_or_none()

    return JobDetail(
        id=job.id, title=job.title, company=job.company,
        location=job.location or "", url=job.url, source=job.source,
        raw_description=job.raw_description,
        match_score=analysis.match_score if analysis else None,
        matching_skills=analysis.matching_skills if analysis else [],
        missing_skills=analysis.missing_skills if analysis else [],
        summary=analysis.summary if analysis else None,
        roadmap=analysis.roadmap if analysis else None,
        cover_letter=analysis.cover_letter if analysis else None,
    )


@app.post("/api/ingest-cv")
async def ingest_cv(file: UploadFile = File(...)):
    """Upload et ingère un document dans le pipeline RAG."""
    allowed = {".pdf", ".tex", ".md", ".txt"}
    suffix = Path(file.filename).suffix.lower()
    if suffix not in allowed:
        raise HTTPException(400, f"File type {suffix} not supported")

    save_path = settings.data_dir / "cv" / "master" / file.filename
    save_path.parent.mkdir(parents=True, exist_ok=True)

    content = await file.read()
    save_path.write_bytes(content)

    count = await ingest_documents([save_path], force_reingest=True)
    return {"message": f"Ingested {count} chunks", "file": file.filename}


@app.get("/api/stats")
async def get_stats(db: AsyncSession = Depends(get_db)):
    """Statistiques pour le tableau de bord."""
    jobs_count = await db.scalar(select(func.count(Job.id)))
    analyzed = await db.scalar(select(func.count(JobAnalysis.id)))
    avg_score = await db.scalar(select(func.avg(JobAnalysis.match_score)))
    top_jobs = await db.execute(
        select(Job.title, Job.company, JobAnalysis.match_score)
        .join(JobAnalysis)
        .order_by(desc(JobAnalysis.match_score))
        .limit(3)
    )
    return {
        "total_jobs": jobs_count or 0,
        "analyzed_jobs": analyzed or 0,
        "avg_score": round(avg_score or 0, 1),
        "top_matches": [
            {"title": t, "company": c, "score": s}
            for t, c, s in top_jobs
        ],
    }
