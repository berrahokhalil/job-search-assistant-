# 01 — Vue d'ensemble

## Qu'est-ce que Job Search Assistant ?

Job Search Assistant est un système multi-agents basé sur l'IA qui automatise
la recherche d'offres d'alternance en IA et Data Science pour Khalil Berraho
(Polytech Lille, septembre 2026).

Le système :
1. Scrape des offres en temps réel via l'API France Travail
2. Extrait les compétences requises par chaque offre via un LLM
3. Compare les compétences avec le profil de Khalil via un pipeline RAG
4. Génère un score de matching, une roadmap d'apprentissage,
   et une lettre de motivation personnalisée

## Ce que le système produit pour chaque offre

| Sortie | Condition | Description |
|---|---|---|
| Score de matching | Toujours | 0-100, basé sur les compétences |
| Résumé | Toujours | 2 phrases générées par LLM |
| Roadmap 6 semaines | Score ≥ 30 | Plan d'apprentissage personnalisé |
| Lettre de motivation | Score ≥ 50 | 4 paragraphes selon méthodologie ATS |

## Zones géographiques ciblées

- **Île-de-France** : départements 75, 92, 93 (prioritaires), ainsi que 77, 78, 91, 94, 95
- **Métropole Lilloise** : communes Lille (59350), Villeneuve-d'Ascq (59220),
  Roubaix (59512), Tourcoing (59599), Lesquin (59273), Lézennes (59359)
- Rayon de 20 km autour des communes lilloise pour la recherche par commune

## Résultats obtenus lors du premier run réel

- 29 offres collectées via France Travail API
- 28 analyses générées (0 erreur)
- 3 lettres de motivation (score ≥ 50)
- 20 roadmaps (score ≥ 30)
- Top match : 52.2/100 — Data Analyst/Data Scientist

## Démarrage rapide

```bash
# 1. Cloner et installer
git clone https://github.com/berrahokhalil/job-search-assistant
cd job-search-assistant
uv sync

# 2. Configurer
cp .env.example .env
# Remplir FRANCE_TRAVAIL_CLIENT_ID, FRANCE_TRAVAIL_CLIENT_SECRET, GROQ_API_KEY

# 3. Lancer
PYTHONPATH=. uv run uvicorn api.main:app --port 8000   # Terminal 1
uv run streamlit run ui/app.py --server.port 8501       # Terminal 2

# 4. Ouvrir http://localhost:8501
```
