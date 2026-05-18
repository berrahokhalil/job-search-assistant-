"""Orchestrateur principal — LangGraph StateGraph avec edges conditionnels basés sur le score."""

from __future__ import annotations

from loguru import logger
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from sqlalchemy import select

from agents import AgentState
from agents.scraper_agent import scraper_node
from agents.skill_extractor import skill_extractor_node
from agents.cv_matcher import cv_matcher_node
from agents.career_advisor import career_advisor_node
from agents.cover_letter_gen import cover_letter_node
from db import AsyncSessionLocal, init_db
from db.models import Job, JobAnalysis


# ── Noeud de persistence ──────────────────────────────────────────────────────

async def save_results_node(state: AgentState) -> AgentState:
    """Noeud LangGraph — persiste tous les résultats de matching dans SQLite."""
    logger.info(f"SaveResults: persisting {len(state['match_results'])} analyses")
    jobs_map = {j.id: j for j in state["jobs"]}

    async with AsyncSessionLocal() as session:
        for result in state["match_results"]:
            db_job = await session.get(Job, result.job_id)
            if db_job:
                db_job.is_processed = True
                db_job.extracted_skills = state["extracted_skills"].get(result.job_id, [])

            existing = await session.execute(
                select(JobAnalysis).where(JobAnalysis.job_id == result.job_id)
            )
            analysis = existing.scalar_one_or_none()

            if analysis:
                analysis.match_score = result.match_score
                analysis.matching_skills = result.matching_skills
                analysis.missing_skills = result.missing_skills
                analysis.summary = result.summary
                analysis.roadmap = result.roadmap
                analysis.cover_letter = result.cover_letter
            else:
                session.add(JobAnalysis(
                    job_id=result.job_id,
                    match_score=result.match_score,
                    matching_skills=result.matching_skills,
                    missing_skills=result.missing_skills,
                    summary=result.summary or "",
                    roadmap=result.roadmap or "",
                    cover_letter=result.cover_letter,
                ))

        await session.commit()

    logger.info("SaveResults: done")
    return state


# ── Fonctions de routage conditionnel ────────────────────────────────────────

def route_after_scraping(state: AgentState) -> str:
    """Saute le pipeline si aucune offre trouvée."""
    if not state["jobs"]:
        logger.warning("Router: no jobs found -> ending pipeline")
        return "end"
    return "extract_skills"


def route_after_matching(state: AgentState) -> str:
    """Route selon le meilleur score : >= 30 -> career_advice, sinon -> save."""
    if not state["match_results"]:
        return "save_results"
    best_score = max(r.match_score for r in state["match_results"])
    if best_score >= 30:
        logger.info(f"Router: best score={best_score:.1f} -> career_advice")
        return "career_advice"
    logger.info(f"Router: best score={best_score:.1f} -> save only")
    return "save_results"


def route_after_advice(state: AgentState) -> str:
    """Après les conseils, décide si la lettre de motivation est nécessaire (score >= 50)."""
    if not state["match_results"]:
        return "save_results"
    best_score = max(r.match_score for r in state["match_results"])
    if best_score >= 50:
        return "cover_letter"
    return "save_results"


# ── Construction du graphe ────────────────────────────────────────────────────

def build_graph() -> StateGraph:
    """Construit le StateGraph LangGraph avec les 6 noeuds et les edges conditionnels.

    Flux :
      scrape -> (no jobs -> END)
      extract_skills -> match_cv
      match_cv -> (score < 30 -> save_results -> END)
               -> (30-49 -> career_advice -> save_results -> END)
               -> (>= 50 -> career_advice -> cover_letter -> save_results -> END)
    """
    graph = StateGraph(AgentState)

    graph.add_node("scrape", scraper_node)
    graph.add_node("extract_skills", skill_extractor_node)
    graph.add_node("match_cv", cv_matcher_node)
    graph.add_node("career_advice", career_advisor_node)
    graph.add_node("cover_letter", cover_letter_node)
    graph.add_node("save_results", save_results_node)

    graph.set_entry_point("scrape")

    graph.add_conditional_edges(
        "scrape",
        route_after_scraping,
        {"extract_skills": "extract_skills", "end": END},
    )
    graph.add_edge("extract_skills", "match_cv")
    graph.add_conditional_edges(
        "match_cv",
        route_after_matching,
        {"career_advice": "career_advice", "save_results": "save_results"},
    )
    graph.add_conditional_edges(
        "career_advice",
        route_after_advice,
        {"cover_letter": "cover_letter", "save_results": "save_results"},
    )
    graph.add_edge("cover_letter", "save_results")
    graph.add_edge("save_results", END)

    return graph


def compile_graph(use_memory: bool = True):
    """Compile le graphe avec MemorySaver optionnel pour la persistence de session."""
    graph = build_graph()
    checkpointer = MemorySaver() if use_memory else None
    return graph.compile(checkpointer=checkpointer)


# ── Point d'entrée principal ──────────────────────────────────────────────────

async def run_pipeline(
    search_query: str = "data scientist alternance",
    jobs: list | None = None,
    thread_id: str = "default",
) -> AgentState:
    """Lance le pipeline multi-agents complet.

    Args:
        search_query: Contexte de recherche en langage naturel
        jobs: Offres pré-chargées (bypasse le scraping si fourni)
        thread_id: ID de session pour la persistence MemorySaver
    """
    await init_db()
    app = compile_graph()

    initial_state: AgentState = {
        "jobs": jobs or [],
        "cv_context": [],
        "extracted_skills": {},
        "match_results": [],
        "current_job_id": None,
        "search_query": search_query,
        "errors": [],
    }

    config = {"configurable": {"thread_id": thread_id}}

    logger.info(f"Pipeline starting -- query='{search_query}'")
    final_state = await app.ainvoke(initial_state, config=config)

    if final_state["errors"]:
        logger.warning(f"Pipeline completed with {len(final_state['errors'])} errors:")
        for err in final_state["errors"]:
            logger.warning(f"  - {err}")

    return final_state
