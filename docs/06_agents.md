# 06 — Les 5 Agents et l'Orchestrateur

## État partagé (AgentState)

```python
class AgentState(TypedDict):
    jobs: list[JobPost]                      # offres à traiter
    cv_context: list[Any]                    # documents RAG récupérés
    extracted_skills: dict[str, list[str]]   # job_id → ["Python", "SQL", ...]
    match_results: list[MatchResult]         # résultats du matching
    current_job_id: str | None               # offre en cours de traitement
    search_query: str                        # requête initiale
    errors: list[str]                        # erreurs non-fatales accumulées
```

## Agent 1 — Scraper (`agents/scraper_agent.py`)

**Rôle** : Collecter les offres d'alternance depuis France Travail API.

**Comportement** :
- Si `state["jobs"]` est déjà rempli (offres injectées manuellement) → skip
- Sinon → appelle `run_all_scrapers()` → `scrape_france_travail()`
- Les nouvelles offres sont sauvegardées en SQLite (déduplication par URL)

**Sortie** : `state["jobs"]` rempli avec des objets `JobPost`

```python
@dataclass
class JobPost:
    id: str            # UUID
    title: str
    company: str
    location: str
    url: str
    raw_description: str
    source: str        # "france_travail"
    extracted_skills: list[str]  # rempli par l'agent suivant
    contract_type: str           # "alternance"
    posted_at: str | None
```

## Agent 2 — Skill Extractor (`agents/skill_extractor.py`)

**Rôle** : Extraire les compétences techniques de chaque offre via LLM.

**Prompt LLM** :
```
Extrais les compétences depuis cette description.
Retourne UNIQUEMENT un JSON :
{"technical_skills": [...], "tools": [...], "methods": [...]}
```

**Parsing** : strip des balises markdown (` ```json`), puis
`json.loads()` avec fallback regex si le JSON est invalide.

**Sortie** : `state["extracted_skills"]` = `{job_id: ["Python", "SQL", "ML", ...]}`

Nombre de skills extrait lors du run réel : de 0 (hors-scope) à 18 (offres IA).

## Agent 3 — CV Matcher (`agents/cv_matcher.py`)

**Rôle** : Calculer le score de matching entre chaque offre et le profil.

**Formule de score** :
```
score = skill_overlap_ratio × 80  +  cosine_similarity × 20
```

- `skill_overlap_ratio` = len(compétences matchées) / len(compétences requises)
- `cosine_similarity` = similarité entre embeddings de la description
  et des chunks RAG récupérés (via `all-MiniLM-L6-v2`)
- Score final dans `[0, 100]`

**Profil de référence** : 19 compétences extraites du profil RAG de Khalil
(Python, ML, LangChain, RAG, SQL, Docker, etc.) + boost sémantique
via le pipeline RAG hybride (ChromaDB + BM25 + reranker).

**Sortie** : `state["match_results"]` avec score, matching_skills, missing_skills,
et un résumé LLM de 2 phrases expliquant le match.

## Agent 4 — Career Advisor (`agents/career_advisor.py`)

**Condition d'activation** : best_score ≥ 30

**Rôle** : Générer un plan d'apprentissage de 6 semaines pour
combler les lacunes identifiées par le CV Matcher.

**Structure de la roadmap** :
```
Semaines 1-2 : compétences prioritaires manquantes
Semaines 3-4 : compétences intermédiaires
Semaines 5-6 : mise en pratique / projet concret
```

Enrichi par le RAG : recherche des projets/cours pertinents
dans la base documentaire (`rag.query_profile()`) pour personnaliser
les recommandations en fonction des projets existants de Khalil.

**Sortie** : `result.roadmap` (texte, ~200 mots) dans chaque `MatchResult`

## Agent 5 — Cover Letter Generator (`agents/cover_letter_gen.py`)

**Condition d'activation** : best_score ≥ 50

**Rôle** : Générer une lettre de motivation selon la méthodologie
ATS de Khalil (fichier `data/cv/methodology/job_application_methodology.md`).

**Structure en 4 paragraphes** :
```
§1 — Positionnement (2 lignes)
§2 — Pourquoi EUX (3-4 lignes, zéro technique)
§3 — Pourquoi CE POSTE (2-3 éléments nommés de l'offre)
§4 — Pourquoi MOI (phrase signature + "terrain fertile")
```

Le RAG récupère via `rag.query_methodology()` :
- La méthodologie de candidature (`doc_type="methodology"`, top-2)
- Les expériences et projets pertinents pour personnaliser la lettre

**Sortie** : `result.cover_letter` (texte brut, ~350 mots)

## Orchestrateur LangGraph (`agents/orchestrator.py`)

### Graphe d'état

```python
StateGraph(AgentState)
  scrape
    ↓ (jobs vides → END)
  extract_skills
    ↓
  match_cv
    ↓ best_score < 30  → save_results → END
    ↓ best_score 30-49 → career_advice → save_results → END
    ↓ best_score ≥ 50  → career_advice → cover_letter → save_results → END
```

### Edges conditionnels

| Nœud source | Condition | Nœud cible |
|---|---|---|
| `scrape` | `not state["jobs"]` | `END` |
| `scrape` | jobs présents | `extract_skills` |
| `match_cv` | `best_score < 30` | `save_results` |
| `match_cv` | `best_score >= 30` | `career_advice` |
| `career_advice` | `best_score < 50` | `save_results` |
| `career_advice` | `best_score >= 50` | `cover_letter` |

### Nœud save_results

Upsert SQLite pour chaque `MatchResult` :
1. Cherche une `JobAnalysis` existante pour ce `job_id`
2. Si trouvée → met à jour tous les champs
3. Si non trouvée → insère une nouvelle `JobAnalysis`
4. Marque `job.is_processed = True`
5. Commit une seule fois après toutes les offres (transaction unique)

### Persistance

`MemorySaver` : checkpointer LangGraph qui sauvegarde l'état complet
entre les nœuds. Identifié par `thread_id` (= `search_id` de l'API).
Permet la reprise en cas d'erreur partielle.

### Point d'entrée

```python
final_state = await run_pipeline(
    search_query="data scientist alternance",
    jobs=None,          # None = scraping réel, list = bypass scraping
    thread_id="uuid"    # identifiant de session
)
```
