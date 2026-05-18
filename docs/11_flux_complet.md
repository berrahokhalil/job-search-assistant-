# 11 — Flux de données de bout en bout

## Scénario complet : "Je lance une recherche"

```
UTILISATEUR clique "Lancer la recherche" dans Streamlit
  ↓
Streamlit → POST /api/search
  {"query": "data scientist alternance", "min_score": 30}
  ↓
FastAPI crée search_id (UUID) → BackgroundTasks.add_task(_run_pipeline_background)
Réponse immédiate : {"search_id": "uuid", "status": "pending"}
  ↓
Streamlit poll GET /api/search/{id}/status toutes les 3s
  ↓
[BACKGROUND] LangGraph démarre : run_pipeline(thread_id=search_id)

═══════════════════════════════════════════════════════
NŒUD 1 — scrape
═══════════════════════════════════════════════════════
→ France Travail OAuth2 :
    POST TOKEN_URL → Bearer token
→ Boucle 3 keywords × 3 depts IDF + 3 keywords × 2 communes Lille
    = 15 appels API (150ms entre chaque)
→ job_normalizer filtre les offres non-AI/Data
→ Déduplication en mémoire par URL
→ Nouvelles offres insérées en SQLite (contrainte UNIQUE sur url)
→ state["jobs"] rempli

Si state["jobs"] vide → END (pipeline court-circuité)

═══════════════════════════════════════════════════════
NŒUD 2 — extract_skills (pour chaque offre)
═══════════════════════════════════════════════════════
→ Description de l'offre envoyée au LLM (Groq llama-3.1-8b-instant)
  Prompt : "Extrais les compétences, retourne JSON uniquement"
→ Parsing JSON avec fallback regex si malformé
→ state["extracted_skills"][job_id] = ["Python", "SQL", "ML", ...]

═══════════════════════════════════════════════════════
NŒUD 3 — match_cv (pour chaque offre)
═══════════════════════════════════════════════════════
→ RAGPipeline.query(skills_text)
    DenseRetriever → ChromaDB cosinus → top-20
    BM25Retriever  → index sparse → top-20
    RRF Fusion     → 1/(60+rank_dense) + 1/(60+rank_sparse)
    CrossEncoder   → (query, doc) pairs → top-3 chunks
→ skill_overlap_ratio = matching_skills / total_required
→ cosine_similarity via all-MiniLM-L6-v2
→ score = skill_overlap × 80 + cosine × 20
→ LLM génère résumé 2 phrases
→ state["match_results"] rempli

═══════════════════════════════════════════════════════
ROUTEUR — route_after_matching
═══════════════════════════════════════════════════════
best_score < 30  → NŒUD save_results directement
best_score ≥ 30  → NŒUD career_advice

═══════════════════════════════════════════════════════
NŒUD 4 — career_advice (si best_score ≥ 30)
═══════════════════════════════════════════════════════
→ RAGPipeline.query_profile(missing_skills) → top-5 chunks profil
→ LLM génère roadmap 6 semaines structurée :
    Semaines 1-2 : compétences prioritaires
    Semaines 3-4 : compétences intermédiaires
    Semaines 5-6 : projet concret
→ result.roadmap rempli pour chaque offre ≥ 30

═══════════════════════════════════════════════════════
ROUTEUR — route_after_advice
═══════════════════════════════════════════════════════
best_score < 50  → NŒUD save_results
best_score ≥ 50  → NŒUD cover_letter

═══════════════════════════════════════════════════════
NŒUD 5 — cover_letter (si best_score ≥ 50)
═══════════════════════════════════════════════════════
→ RAGPipeline.query_methodology(context) → top-2 chunks méthodologie
→ RAGPipeline.query_profile(skills) → projets/expériences pertinents
→ LLM génère lettre 4 paragraphes (méthodologie ATS Khalil)
→ result.cover_letter rempli pour chaque offre ≥ 50

═══════════════════════════════════════════════════════
NŒUD 6 — save_results
═══════════════════════════════════════════════════════
→ Pour chaque MatchResult :
    SELECT JobAnalysis WHERE job_id = result.job_id
    Si trouvé → UPDATE (upsert)
    Sinon     → INSERT JobAnalysis
    job.is_processed = True
    job.extracted_skills = skills_list
→ session.commit() (une seule transaction)

═══════════════════════════════════════════════════════
FIN DU PIPELINE
═══════════════════════════════════════════════════════

search_store[search_id] = {"status": "done", "job_count": N}
  ↓
Streamlit poll → status == "done"
  ↓
UTILISATEUR navigue vers page Offres
  ↓
GET /api/jobs?min_score=30&limit=50
  ↓
JOIN(Job, JobAnalysis) ORDER BY match_score DESC
  ↓
UTILISATEUR clique sur une offre → GET /api/jobs/{id}
  ↓
Affichage : radar chart | roadmap | lettre de motivation
```

## Flux de données dans l'AgentState

```
state initial :
  jobs=[]              ← rempli par scraper_node
  extracted_skills={}  ← rempli par skill_extractor_node (job_id → skills)
  match_results=[]     ← rempli par cv_matcher_node
  cv_context=[]        ← utilisé par career_advisor_node et cover_letter_node
  errors=[]            ← accumulé par chaque nœud en cas d'erreur non-fatale
  search_query="data scientist alternance"
  current_job_id=None  ← utilisé en interne par certains nœuds
```

## Gestion des erreurs

Les erreurs non-fatales (un job qui échoue) sont ajoutées à `state["errors"]`
sans interrompre le pipeline. Le rapport final affiche le nombre d'erreurs.

Les erreurs fatales (token OAuth2 invalide, LLM inaccessible) propagent
une exception qui est capturée dans `_run_pipeline_background()` et
stockée dans `search_store[search_id]["status"] = "error"`.
