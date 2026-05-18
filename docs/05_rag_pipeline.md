# 05 — Pipeline RAG

## Qu'est-ce que le RAG ?

RAG (Retrieval-Augmented Generation) est une technique qui enrichit
les réponses d'un LLM avec des documents pertinents récupérés
depuis une base de connaissances. Ici, la base de connaissances
représente le profil complet de Khalil (CV, projets, expériences,
certifications, méthodologie).

## Architecture du pipeline RAG

```
Documents (CV, projets, expériences, certifications)
               ↓
          [Chunker]
   Découpe en morceaux cohérents par section/paragraphe
               ↓
          [Embedder]
   all-MiniLM-L6-v2 → vecteurs 384 dimensions
               ↓
    ┌──────────┴──────────┐
[ChromaDB]          [BM25 Index]
Recherche dense     Recherche sparse
    ↓                    ↓
    └───── [RRF Fusion] ─┘
      Reciprocal Rank Fusion
               ↓
   [Cross-Encoder Reranker]
   ms-marco-MiniLM-L6-v2
               ↓
   Top-N documents les plus pertinents
```

## Les composants

### 1. Chunker (`rag/chunker.py`)

**CVChunker** — découpe un CV LaTeX/Markdown par sections détectées via regex :
`FORMATION | EXPÉRIENCE | PROJETS | COMPÉTENCES | CERTIFICATIONS | ACTIVITÉS | LANGUES`

Chaque section = 1 chunk. Le header du CV (nom, contact) = 1 chunk séparé.

**ProjectChunker** — découpe par paragraphes avec overlap de 2 phrases
pour ne pas perdre le contexte entre les morceaux.

Formats supportés : `.tex`, `.md`, `.pdf`, `.txt`

### 2. Embedder (`rag/embedder.py`)

Modèle : `all-MiniLM-L6-v2` (sentence-transformers, pas Ollama)
- Dimensions : 384
- Taille : ~80 MB
- Chargement : lazy via `@lru_cache` (au premier appel uniquement)

Ingestion idempotente : si un fichier est déjà indexé
(détecté par métadonnée `source` dans ChromaDB), il est sauté.
Le flag `force_reingest=True` dans `ingest_documents()` force la
ré-ingestion (utilisé par l'endpoint `/api/ingest-cv`).

### 3. Pipeline Hybride (`rag/pipeline.py`)

**DenseRetriever** : recherche par similarité cosinus dans ChromaDB.
Retourne les `k` documents les plus proches vectoriellement.

**BM25Retriever** : recherche par correspondance de mots-clés (TF-IDF amélioré).
Le corpus est rechargé depuis ChromaDB avec un TTL de 10 minutes
(`_refresh_corpus()` déclenché si `time.time() - _last_refresh > 600`).

**Reciprocal Rank Fusion** :
```
RRF_score(doc) = 1/(60 + rank_dense) + 1/(60 + rank_sparse)
```
Combine les deux classements pour un meilleur recall global.
La constante 60 est le paramètre standard recommandé par la littérature.

### 4. Reranker (`rag/reranker.py`)

Modèle : `cross-encoder/ms-marco-MiniLM-L6-v2` (chargé via `@lru_cache`)
- Prend des paires `(query, document)` en entrée
- Prédit un score de pertinence plus précis que la similarité cosinus
- Appliqué sur les top-10 de la fusion RRF → retourne top-N (défaut : 3)
- Fallback sur l'ordre original si le modèle échoue

### 5. RAGPipeline — point d'entrée (`rag/reranker.py`)

```python
rag = RAGPipeline()

# Recherche générale
docs = await rag.query(
    query_text="Python machine learning",
    doc_type_filter="project",   # cv | project | experience | certification | methodology | profile
    top_n=3,
    retrieval_k=10,
)

# Raccourcis spécialisés
docs = await rag.query_profile(skill="LangChain")      # CV + expériences + projets
docs = await rag.query_methodology(context="startup IA")  # méthodologie candidature
```

## Base documentaire indexée

| Type (`doc_type`) | Contenu | Chunks (approx.) |
|---|---|---|
| `cv` | BERRAHO_CV.tex | ~8 |
| `methodology` | job_application_methodology.md | ~20 |
| `profile` | khalil_profile.md | ~5 |
| `project` | 5 fiches projets | ~30 |
| `experience` | 2 fiches expériences | ~15 |
| `certification` | 5 fiches certifications | ~15 |
| `other` | divers | ~53 |
| **Total** | **~15 fichiers** | **146 chunks** |

## Ajouter un document au RAG

Via l'interface Streamlit (page Profil) ou via l'API :

```bash
curl -X POST http://localhost:8000/api/ingest-cv \
  -F "file=@nouveau_projet.md"
```

Via Python directement :

```python
from rag.embedder import ingest_documents
from pathlib import Path

count = await ingest_documents(
    [Path("data/projects/nouveau_projet.md")],
    force_reingest=True
)
print(f"{count} chunks ingérés")
```
