# 12 — Décisions techniques et justifications

## Pourquoi LangGraph plutôt que LangChain simple ?

LangChain permet des chaînes séquentielles linéaires (`chain = A | B | C`).
LangGraph ajoute :
- **Edges conditionnels** : brancher le workflow selon la valeur du score
  (score < 30 → save directement, score ≥ 50 → générer une lettre)
- **État partagé typé** : un seul objet `AgentState (TypedDict)` traversant
  tous les nœuds, sans passer de valeurs manuellement entre les appels
- **MemorySaver** : persistance de l'état entre les nœuds pour la reprise
  en cas d'erreur partielle, identifiée par `thread_id`
- **Observabilité** : chaque nœud est tracé individuellement dans les logs

## Pourquoi Hybrid Search (dense + sparse) ?

La recherche dense seule (ChromaDB cosinus) manque les correspondances
exactes de mots-clés techniques ("LangGraph", "MCMC", "aiosqlite").
La recherche sparse BM25 seule manque les correspondances sémantiques
("apprentissage automatique" ≠ "machine learning" pour le cosinus).

La fusion RRF (`1/(60+rank_dense) + 1/(60+rank_sparse)`) combine les deux
classements sans nécessiter de calibration des poids — la constante 60
est le paramètre recommandé par Cormack et al. (2009).

## Pourquoi un Cross-Encoder reranker ?

Les embeddings bi-encoder (`all-MiniLM-L6-v2`) calculent les vecteurs
de la query et de chaque document séparément → approximation rapide
mais imprécise pour les requêtes longues.

Le cross-encoder (`ms-marco-MiniLM-L6-v2`) traite la paire
`(query, document)` ensemble → score de pertinence plus précis,
mais O(N) inférences. Il n'est appliqué que sur le top-10 de la
fusion RRF pour limiter le coût, et retourne le top-3 final.

## Pourquoi Groq plutôt qu'Ollama en production ?

| Critère | Ollama local | Groq cloud |
|---|---|---|
| Vitesse | ~49s/requête | ~1s/requête |
| Coût | Gratuit | Gratuit (14k req/jour) |
| Dépendances | GPU recommandé | Connexion internet |
| Confidentialité | Totale | Données envoyées à Groq |
| Modèle | llama3.1:8b | llama-3.1-8b-instant |

Pour 29 offres × 3-4 appels LLM ≈ 100 appels → Groq ≈ 2 min vs Ollama ≈ 40 min.
Le flag `use_groq_fallback` (activé si `GROQ_API_KEY` non-vide) permet
de basculer sans changer le code.

**Attention** : le modèle `llama3-8b-8192` a été décommissionné par Groq
en mai 2025. Utiliser `llama-3.1-8b-instant`.

## Pourquoi France Travail API uniquement ?

- **Légal** : API officielle, données publiques, OAuth2 avec scope explicite
- **Fiable** : 99.9% uptime, données structurées (JSON normalisé)
- **Pertinent** : filtre natif `typeContrat`, filtres géographiques précis
  (département, commune + rayon)
- Toutes les autres sources testées ont été bloquées :
  Indeed (anti-bot), La Bonne Alternance (endpoint déprécié),
  WTTJ (Cloudflare), JobTeaser (login wall)

## Pourquoi SQLite plutôt que PostgreSQL ?

Le projet est local et mono-utilisateur.
SQLite avec `aiosqlite` offre :
- Zéro configuration, zéro serveur à démarrer
- Async natif via `aiosqlite` (compatible SQLAlchemy 2.0)
- Performances suffisantes pour < 10 000 offres
- Backup trivial (1 fichier `data/jobs.db`)

Migration vers PostgreSQL possible en changeant uniquement
`DATABASE_URL=postgresql+asyncpg://user:pass@host/db` dans `.env`.
Aucun code à modifier grâce à l'abstraction SQLAlchemy.

## Pourquoi uv plutôt que pip / poetry ?

| Critère | pip | poetry | uv |
|---|---|---|---|
| Vitesse installation | lente | moyenne | 10-100× plus rapide |
| Lock file | non | oui | oui (`uv.lock`) |
| Résolution déterministe | non | oui | oui |
| Compatible pyproject.toml | partiel | oui | oui (PEP 517) |
| Gestion .venv intégrée | non | oui | oui |

`uv sync` résout, télécharge et installe toutes les dépendances en une commande.

## Pourquoi pydantic-settings pour la configuration ?

Alternative classique : `python-dotenv` + accès `os.environ`.

`pydantic-settings` ajoute :
- Validation et typage automatique (`api_port: int` → erreur si non-entier)
- Valeurs par défaut déclaratives
- `@computed_field` pour les champs dérivés (`use_groq_fallback`, `data_dir`)
- `@field_validator` pour la normalisation (`strip_trailing_slash`, `create_chroma_dir`)
- `@lru_cache` sur `get_settings()` → singleton thread-safe

## Pourquoi `all-MiniLM-L6-v2` et non `nomic-embed-text` pour les embeddings RAG ?

`nomic-embed-text` nécessite Ollama (serveur externe).
`all-MiniLM-L6-v2` via `sentence-transformers` est chargé
en mémoire Python (`@lru_cache`) → pas de dépendance réseau pour l'inférence.
Les deux sont de taille similaire (~80 MB) et produisent des embeddings
de qualité comparable pour la recherche sémantique en français/anglais.

## Score de matching : formule 80/20

Le ratio 80% skill_overlap / 20% cosine_similarity est un compromis empirique :
- **80% skill overlap** : mesure objective et directement interprétable
  (3 skills sur 5 = 60% overlap = 48/100)
- **20% cosine similarity** : capture la pertinence globale du profil
  même quand les mots-clés exacts diffèrent (ex : "ML" vs "machine learning")

Un ratio 100% overlap sans sémantique rate les synonymes.
Un ratio 100% sémantique sans overlap peut scorer haut des offres
hors-scope qui partagent du vocabulaire générique.
