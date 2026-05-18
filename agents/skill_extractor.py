"""Extraction de compétences depuis les descriptions d'offres via LLM."""

import json
import re

from langchain_core.messages import HumanMessage, SystemMessage
from loguru import logger

from agents import AgentState, get_llm

SYSTEM_PROMPT = """You are a technical skill extractor specialized in
Data Science and AI job offers in France.
Extract skills from the job description.
Return ONLY a valid JSON object, no markdown, no explanation:
{
  "technical_skills": ["Python", "SQL", ...],
  "soft_skills": ["autonomie", "rigueur", ...],
  "tools": ["Docker", "Git", ...],
  "methods": ["RAG", "MLOps", ...],
  "seniority": "junior|mid|senior",
  "years_experience": 0
}"""


def _parse_skills_json(text: str) -> dict:
    """Parse la sortie JSON du LLM, supprime les fences markdown si présentes."""
    text = re.sub(r"```(?:json)?", "", text).strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", text, re.DOTALL)
        if match:
            try:
                return json.loads(match.group())
            except json.JSONDecodeError:
                pass
        return {
            "technical_skills": [],
            "soft_skills": [],
            "tools": [],
            "methods": [],
            "seniority": "junior",
            "years_experience": 0,
        }


def extract_skills_from_text(description: str) -> list[str]:
    """Extrait toutes les compétences uniques d'une description via LLM."""
    llm = get_llm()
    truncated = description[:3000]
    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=f"Job description:\n{truncated}"),
    ]
    try:
        response = llm.invoke(messages)
        parsed = _parse_skills_json(response.content)
        all_skills = (
            parsed.get("technical_skills", [])
            + parsed.get("tools", [])
            + parsed.get("methods", [])
        )
        return list(dict.fromkeys(s for s in all_skills if s))
    except Exception as e:
        logger.error(f"Skill extraction failed: {e}")
        return []


def skill_extractor_node(state: AgentState) -> AgentState:
    """Noeud LangGraph — extrait les compétences de toutes les offres non traitées."""
    logger.info(f"SkillExtractor: processing {len(state['jobs'])} jobs")
    extracted = dict(state.get("extracted_skills", {}))
    errors = list(state.get("errors", []))

    for job in state["jobs"]:
        if job.id in extracted:
            continue
        try:
            skills = extract_skills_from_text(job.raw_description)
            extracted[job.id] = skills
            job.extracted_skills = skills
            logger.info(f"  -> {job.title[:40]}: {len(skills)} skills extracted")
        except Exception as e:
            errors.append(f"SkillExtractor error for {job.id}: {e}")

    return {**state, "extracted_skills": extracted, "errors": errors}
