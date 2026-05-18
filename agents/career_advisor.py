"""Generation du plan d'apprentissage pour combler les lacunes identifiees."""

from langchain_core.messages import HumanMessage, SystemMessage
from loguru import logger

from agents import AgentState, get_llm, get_rag

ROADMAP_PROMPT = """Tu es un conseiller carriere expert en Data Science et IA en France.
Le candidat est Khalil Berraho, eleve ingenieur a Polytech Lille,
cherchant une alternance Data Science / AI Engineering (septembre 2026).

Genere un plan d'apprentissage de 6 semaines pour combler les lacunes,
en francais, structure ainsi :
- Semaines 1-2 : [competences prioritaires]
- Semaines 3-4 : [competences intermediaires]
- Semaines 5-6 : [mise en pratique / projet]
Sois concis et actionnable. Maximum 200 mots."""


async def generate_roadmap(
    job_title: str,
    company: str,
    missing_skills: list[str],
    matching_skills: list[str],
) -> str:
    llm = get_llm()
    rag = get_rag()
    context_docs = await rag.query(
        " ".join(missing_skills[:5]), doc_type_filter=None, top_n=3
    )
    context = "\n".join(d.content[:200] for d in context_docs)

    prompt = f"""Poste vise: {job_title} @ {company}
Competences manquantes (prioritaires): {', '.join(missing_skills[:8])}
Competences deja maitrisees: {', '.join(matching_skills[:8])}
Contexte profil candidat:
{context}"""

    try:
        msgs = [SystemMessage(content=ROADMAP_PROMPT), HumanMessage(content=prompt)]
        return llm.invoke(msgs).content.strip()
    except Exception as e:
        logger.error(f"Roadmap generation failed: {e}")
        return f"Competences a acquerir en priorite : {', '.join(missing_skills[:5])}"


async def career_advisor_node(state: AgentState) -> AgentState:
    """
    Noeud LangGraph — genere le plan d'apprentissage.
    Declenche uniquement si 30 <= match_score < 50 OU score >= 50.
    """
    logger.info("CareerAdvisor: generating roadmaps")
    errors = list(state.get("errors", []))
    results = list(state["match_results"])
    jobs_map = {j.id: j for j in state["jobs"]}

    for result in results:
        if result.match_score < 30:
            continue
        job = jobs_map.get(result.job_id)
        if not job:
            continue
        try:
            roadmap = await generate_roadmap(
                job.title,
                job.company,
                result.missing_skills,
                result.matching_skills,
            )
            result.roadmap = roadmap
        except Exception as e:
            errors.append(f"CareerAdvisor error for {result.job_id}: {e}")

    return {**state, "match_results": results, "errors": errors}
