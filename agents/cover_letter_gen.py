"""Generation de lettres de motivation personnalisees via LLM + RAG."""

from langchain_core.messages import HumanMessage, SystemMessage
from loguru import logger

from agents import AgentState, get_llm, get_rag

COVER_LETTER_SYSTEM = """Tu es un expert en redaction de lettres de motivation
pour Khalil Berraho, eleve ingenieur a Polytech Lille.

STRUCTURE OBLIGATOIRE (4 paragraphes, 350 mots max) :

P1 - POSITIONNEMENT (2 lignes)
"Eleve ingenieur en Informatique, Statistiques et Intelligence Artificielle
a Polytech Lille, dans le cadre d'un double diplome international, je vous
adresse ma candidature pour [POSTE EXACT] au sein de [ENTREPRISE]."

P2 - POURQUOI EUX (3-4 lignes)
Ce qui distingue l'entreprise. ZERO contenu technique.

P3 - POURQUOI CE POSTE (3-4 lignes)
Nommer 2-3 elements specifiques de l'offre.

P4 - POURQUOI MOI (3-4 lignes)
Phrase signature : "Je suis quelqu'un qui ne se contente pas de fonctionner
sous pression : je performe."
Terminer : "[Entreprise] represente precisement le terrain fertile sur lequel
je veux construire mon expertise."

CLOSING :
"Disponible a partir de septembre 2026, je serais honore de pouvoir vous
presenter ma candidature lors d'un entretien."

REGLES : Pas de --- dans le texte. Pas de contenu technique.
Nommer l'entreprise au moins 2 fois. Repondre en texte brut, pas de markdown."""


async def generate_cover_letter(
    job_title: str,
    company: str,
    location: str,
    job_description: str,
    matching_skills: list[str],
    missing_skills: list[str],
) -> str:
    llm = get_llm()
    rag = get_rag()

    methodology_docs = await rag.query_methodology("cover letter paragraphs style")
    cv_docs = await rag.query("experience projet profil", top_n=4)

    methodology_context = "\n".join(d.content[:300] for d in methodology_docs)
    cv_context = "\n".join(d.content[:200] for d in cv_docs)

    prompt = f"""Poste : {job_title}
Entreprise : {company} ({location})
Competences matchees : {', '.join(matching_skills[:6])}

Extrait de l'offre :
{job_description[:1500]}

Profil candidat (contexte RAG) :
{cv_context}

Methodologie de redaction :
{methodology_context}

Redige la lettre de motivation complete."""

    try:
        msgs = [SystemMessage(content=COVER_LETTER_SYSTEM), HumanMessage(content=prompt)]
        return llm.invoke(msgs).content.strip()
    except Exception as e:
        logger.error(f"Cover letter generation failed: {e}")
        return ""


async def cover_letter_node(state: AgentState) -> AgentState:
    """
    Noeud LangGraph — genere la lettre de motivation.
    Declenche uniquement si match_score >= 50.
    """
    logger.info("CoverLetterGen: generating letters")
    errors = list(state.get("errors", []))
    results = list(state["match_results"])
    jobs_map = {j.id: j for j in state["jobs"]}

    for result in results:
        if result.match_score < 50:
            continue
        job = jobs_map.get(result.job_id)
        if not job:
            continue
        try:
            letter = await generate_cover_letter(
                job.title,
                job.company,
                job.location,
                job.raw_description,
                result.matching_skills,
                result.missing_skills,
            )
            result.cover_letter = letter
            logger.info(f"  -> Cover letter generated for {job.company}")
        except Exception as e:
            errors.append(f"CoverLetter error for {result.job_id}: {e}")

    return {**state, "match_results": results, "errors": errors}
