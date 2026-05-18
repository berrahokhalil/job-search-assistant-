"""Validation rapide des agents : SkillExtractor + CVMatcher."""

import asyncio

from agents import AgentState, JobPost
from agents.cv_matcher import cv_matcher_node
from agents.skill_extractor import skill_extractor_node


async def main() -> None:
    sample_job = JobPost(
        id="test-001",
        title="Data Scientist Alternant",
        company="TestCorp",
        location="Lille",
        url="https://example.com/job/1",
        raw_description="""
        Nous recherchons un alternant Data Scientist maitrisant Python,
        SQL, Machine Learning, LangChain, RAG et Docker.
        Vous travaillerez sur des pipelines NLP et des systemes LLM.
        Autonomie, rigueur et curiosite sont essentiels.
        """,
        source="test",
    )

    state: AgentState = {
        "jobs": [sample_job],
        "cv_context": [],
        "extracted_skills": {},
        "match_results": [],
        "current_job_id": None,
        "search_query": "data scientist alternance Lille",
        "errors": [],
    }

    print("Test 1: SkillExtractor...")
    state = skill_extractor_node(state)
    skills = state["extracted_skills"].get("test-001", [])
    print(f"  -> {len(skills)} skills: {skills[:5]}")

    print("\nTest 2: CVMatcher...")
    state = await cv_matcher_node(state)
    result = state["match_results"][0]
    print(f"  -> score={result.match_score}, matching={result.matching_skills[:3]}")
    print(f"  -> summary: {result.summary[:80]}")

    print("\nAgents OK")


if __name__ == "__main__":
    asyncio.run(main())
