"""Test du pipeline orchestrateur complet avec 2 offres mock (sans scraping réel)."""

import asyncio

from agents import JobPost
from agents.orchestrator import run_pipeline


async def main() -> None:
    mock_jobs = [
        JobPost(
            id="orch-test-001",
            title="Apprenti Data Scientist H/F",
            company="TechCorp Paris",
            location="75 - Paris",
            url="https://example.com/job/orch-001",
            raw_description="""
            Nous recherchons un alternant Data Scientist.
            Missions : developpement de modeles ML (Python, Scikit-learn, PyTorch),
            mise en place de pipelines RAG avec LangChain, deploiement Docker.
            Profil : etudiant en ecole d ingenieur, maitrise Python, SQL,
            Machine Learning. Autonomie et curiosite requises.
            Contrat : alternance 12 mois, Paris, a partir de septembre 2026.
            """,
            source="test",
        ),
        JobPost(
            id="orch-test-002",
            title="Alternance Data Engineer",
            company="DataFirm Lille",
            location="59 - Lille",
            url="https://example.com/job/orch-002",
            raw_description="""
            Poste : Data Engineer alternant.
            Stack : Spark, Kafka, Airflow, SQL, Python.
            Missions : construction de pipelines de donnees,
            orchestration ETL, qualite des donnees.
            Profil : Bac+4/5, Java ou Scala souhaite.
            """,
            source="test",
        ),
    ]

    print("Starting full orchestrator test with 2 mock jobs...")
    print("(skipping real scraping -- jobs injected directly)\n")

    final_state = await run_pipeline(
        search_query="data scientist alternance",
        jobs=mock_jobs,
        thread_id="test-session-001",
    )

    print(f"\n{'='*55}")
    print("PIPELINE RESULTS")
    print(f"{'='*55}")
    print(f"Jobs processed    : {len(final_state['jobs'])}")
    skills_total = sum(len(v) for v in final_state["extracted_skills"].values())
    print(f"Skills extracted  : {skills_total} total")
    print(f"Match results     : {len(final_state['match_results'])}")
    print(f"Errors            : {len(final_state['errors'])}")

    for result in final_state["match_results"]:
        job = next(j for j in final_state["jobs"] if j.id == result.job_id)
        print(f"\n-- {job.title} @ {job.company}")
        print(f"   Score     : {result.match_score}/100")
        print(f"   Matching  : {result.matching_skills[:4]}")
        print(f"   Missing   : {result.missing_skills[:4]}")
        summary_preview = (result.summary or "")[:80]
        print(f"   Summary   : {summary_preview}...")
        print(f"   Roadmap   : {'generated' if result.roadmap else 'skipped'}")
        print(f"   Cover Ltr : {'generated' if result.cover_letter else 'skipped'}")

    if final_state["errors"]:
        print("\nErrors:")
        for e in final_state["errors"]:
            print(f"  [!] {e}")

    print("\nOrchestrator test complete")


if __name__ == "__main__":
    asyncio.run(main())
