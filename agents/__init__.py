"""Package agents — orchestration multi-agents LangGraph pour la recherche d'alternance."""

from dataclasses import dataclass, field
from functools import lru_cache
from typing import Any, TypedDict

from langchain_core.language_models import BaseChatModel
from langchain_ollama import ChatOllama

from config import settings
from rag.reranker import RAGPipeline


@dataclass
class JobPost:
    """Offre d'emploi normalisée depuis n'importe quelle source de scraping."""

    id: str = ""
    title: str = ""
    company: str = ""
    location: str = ""
    url: str = ""
    raw_description: str = ""
    source: str = ""
    extracted_skills: list[str] = field(default_factory=list)
    contract_type: str = "alternance"
    posted_at: str | None = None


@dataclass
class MatchResult:
    """Résultat du matching CV vs offre."""

    job_id: str
    match_score: float
    matching_skills: list[str]
    missing_skills: list[str]
    summary: str = ""
    roadmap: str = ""
    cover_letter: str | None = None


class AgentState(TypedDict):
    """État partagé circulant dans le pipeline LangGraph."""

    jobs: list[JobPost]
    cv_context: list[Any]  # list[Document] from RAG
    extracted_skills: dict[str, list[str]]  # job_id -> skills
    match_results: list[MatchResult]
    current_job_id: str | None
    search_query: str
    errors: list[str]


@lru_cache(maxsize=1)
def get_llm() -> BaseChatModel:
    """LLM principal (Ollama) avec fallback Groq si configuré."""
    llm = ChatOllama(
        model=settings.ollama_model,
        base_url=settings.ollama_base_url,
        temperature=0.1,
    )
    if settings.use_groq_fallback:
        from langchain_groq import ChatGroq

        return ChatGroq(
            model="llama-3.1-8b-instant",
            api_key=settings.groq_api_key,
            temperature=0.1,
        )
    return llm


@lru_cache(maxsize=1)
def get_rag() -> RAGPipeline:
    return RAGPipeline()
