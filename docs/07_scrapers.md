# 07 — Stratégie de scraping

## Source unique : France Travail API

Après évaluation de plusieurs sources, **France Travail API** a été
retenu comme source unique pour sa fiabilité et sa légalité.

## Sources évaluées et décisions

| Source | Décision | Raison |
|---|---|---|
| **France Travail API** | Actif | Officiel, OAuth2, 29+ offres pertinentes |
| Indeed RSS | Désactivé | Bloque les requêtes automatisées |
| La Bonne Alternance | Désactivé | Endpoint `/api/V1/jobs` déprécié |
| Welcome to the Jungle | Désactivé | Cloudflare anti-bot bloque les requêtes |
| JobTeaser | Désactivé | Login wall détecté sur les pages offres |
| LinkedIn | Jamais tenté | Anti-scraping très agressif, risque de ban |

## France Travail API — Fonctionnement

### Authentification OAuth2

```
POST https://entreprise.francetravail.fr/connexion/oauth2/access_token
     ?realm=/partenaire

Body (x-www-form-urlencoded):
  grant_type=client_credentials
  client_id=PAR_xxxxx
  client_secret=xxxxx
  scope=api_offresdemploiv2 o2dsoffre

→ {"access_token": "Bearer ...", "expires_in": 1499}
```

Token valide 25 minutes. Le code obtient un nouveau token à chaque run
(pas de cache inter-sessions).

### Recherche d'offres

```
GET https://api.francetravail.io/partenaire/offresdemploi/v2/offres/search
    ?motsCles=alternance+data+scientist
    &departement=75
    &range=0-29
    &sort=1

→ {"resultats": [...], "Content-Range": "0-29/150"}
```

Statuts retournés : `200` (résultats exacts) ou `206` (résultats partiels).
Les deux sont traités comme succès.

### Paramètres utilisés

```python
# Mots-clés recherchés (3 premiers de la liste)
AI_DATA_KEYWORDS = [
    "data scientist", "machine learning", "intelligence artificielle",
    "data engineer", "nlp", "deep learning", "mlops", "data analyst",
]

# Départements IDF (3 prioritaires)
IDF_DEPARTMENTS = ["75", "92", "93"]

# Communes Lille métropole
LILLE_COMMUNES = ["59350", "59220"]  # Lille, Villeneuve-d'Ascq

# Rayon de recherche par commune
distance = 20  # km

# Rate limiting : 150ms entre chaque appel (limite API = 10/sec)
await asyncio.sleep(0.15)
```

### Volume d'appels par run

```
3 keywords × 3 depts IDF    = 9 appels département
3 keywords × 2 communes     = 6 appels commune
Total : 15 appels API / run
```

### Normalisation (`scrapers/job_normalizer.py`)

Chaque offre brute passe par `normalize_job()` qui :
1. Nettoie le HTML de la description (`clean_html()` via BeautifulSoup)
2. Vérifie que l'offre est bien liée à l'IA/Data (`is_ai_data_related()`)
   — filtre par mots-clés dans le titre et la description
3. Retourne un `JobPost` standardisé ou `None` si hors-scope

### Déduplication

La déduplication est faite en deux niveaux :
1. **En mémoire** (dans le scraper) : dictionnaire `{url: JobPost}`
   — les doublons du même run sont éliminés
2. **En base** (dans le nœud save) : contrainte `UNIQUE` sur `jobs.url`
   — les offres déjà vues lors d'un run précédent sont ignorées via
   `INSERT OR IGNORE` (SQLAlchemy gère la contrainte)

### Modèle de données retourné

```python
JobPost(
    id="uuid-généré",
    title="Data Scientist Alternant H/F",
    company="Entreprise non precisee",   # France Travail masque certaines entreprises
    location="75 - Paris",
    url="https://candidat.francetravail.fr/...",
    raw_description="Texte nettoyé...",
    source="france_travail",
    posted_at=datetime(2026, 5, 15),
    contract_type="alternance",
)
```

## Ajouter une nouvelle source de scraping

1. Créer `scrapers/nouvelle_source.py` avec une fonction async
   `scrape_nouvelle_source() -> list[JobPost]`
2. Appeler `normalize_job()` pour chaque offre brute
3. Enregistrer la fonction dans `scrapers/scraper_agent.py`
   dans `run_all_scrapers()`
