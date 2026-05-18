"""Matching CV vs offre via RAG + comparaison de compétences."""

import asyncio

import numpy as np
from langchain_core.messages import HumanMessage, SystemMessage
from loguru import logger
from sentence_transformers import SentenceTransformer

from agents import AgentState, MatchResult, get_llm, get_rag

SUMMARY_PROMPT = """Tu es un conseiller carrière pour un étudiant français en Data Science.
Étant donné les compétences de l'offre et le profil du candidat,
écris un résumé de 2 phrases en français de la qualité du match.
Sois direct et factuel. Pas de markdown."""


def _cosine_similarity(a: list[float], b: list[float]) -> float:
    va, vb = np.array(a), np.array(b)
    denom = np.linalg.norm(va) * np.linalg.norm(vb)
    return float(np.dot(va, vb) / denom) if denom > 0 else 0.0


def compute_match(
    job_skills: list[str],
    profile_skills: list[str],
    cv_docs: list,
    job_description: str,
) -> tuple[float, list[str], list[str]]:
    """
    Calcule le score de match (0-100) :
    - 80% : ratio de recouvrement des compétences
    - 20% : boost sémantique par similarité cosinus sur embeddings
    """
    if not job_skills:
        return 0.0, [], []

    profile_lower = {s.lower() for s in profile_skills}

    matching = [s for s in job_skills if s.lower() in profile_lower]
    missing = [s for s in job_skills if s.lower() not in profile_lower]

    skill_score = (len(matching) / len(job_skills)) * 80

    semantic_boost = 0.0
    try:
        model = SentenceTransformer("all-MiniLM-L6-v2")
        cv_text = " ".join(doc.content for doc in cv_docs[:3])
        if cv_text and job_description:
            emb_cv = model.encode([cv_text])[0].tolist()
            emb_job = model.encode([job_description[:1000]])[0].tolist()
            semantic_boost = _cosine_similarity(emb_cv, emb_job) * 20
    except Exception:
        pass

    final_score = min(100.0, skill_score + semantic_boost)
    return round(final_score, 1), matching, missing


def _generate_summary(
    job_title: str,
    company: str,
    matching: list[str],
    missing: list[str],
    score: float,
) -> str:
    llm = get_llm()
    prompt = f"""Poste: {job_title} @ {company}
Score: {score}/100
Competences matchees: {', '.join(matching[:8])}
Competences manquantes: {', '.join(missing[:5])}"""
    try:
        msgs = [SystemMessage(content=SUMMARY_PROMPT), HumanMessage(content=prompt)]
        return llm.invoke(msgs).content.strip()
    except Exception:
        return f"Score de matching : {score}/100. {len(matching)} competences correspondantes."


async def cv_matcher_node(state: AgentState) -> AgentState:
    """Noeud LangGraph — matche chaque offre contre le CV de Khalil via RAG."""
    logger.info("CVMatcher: starting matching")
    rag = get_rag()
    errors = list(state.get("errors", []))
    results = list(state.get("match_results", []))

    profile_skills = [
        "Python", "SQL", "R", "Java", "PyTorch", "Scikit-learn",
        "NumPy", "pandas", "LangChain", "LangGraph", "Docker",
        "Git", "LaTeX", "Machine Learning", "NLP", "RAG",
        "Transfer Learning", "MCMC", "Computer Vision",
    ]

    for job in state["jobs"]:
        job_skills = state["extracted_skills"].get(job.id, [])
        cv_docs = await rag.query(
            " ".join(job_skills[:10]) or job.title,
            top_n=5,
        )
        score, matching, missing = compute_match(
            job_skills, profile_skills, cv_docs, job.raw_description
        )
        summary = _generate_summary(
            job.title, job.company, matching, missing, score
        )
        results.append(
            MatchResult(
                job_id=job.id,
                match_score=score,
                matching_skills=matching,
                missing_skills=missing,
                summary=summary,
            )
        )
        logger.info(f"  -> {job.title[:40]}: score={score}")

    results.sort(key=lambda r: r.match_score, reverse=True)
    return {**state, "match_results": results, "errors": errors}
