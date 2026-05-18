# Projet — Job Search Assistant (2026)

## Description
Système multi-agents d'aide à la recherche d'alternance en IA et Data Science.
Projet personnel fullstack développé avec Claude Code (Anthropic).
En cours de développement — mai 2026.

## Objectif
Automatiser la recherche, l'analyse et la candidature à des offres d'alternance
(IDF + Lille métropole) en combinant scraping, RAG, et orchestration multi-agents.

## Architecture
Système composé de 5 agents orchestrés par LangGraph :
- **Scraper Agent** : collecte des offres (France Travail API, La Bonne Alternance,
  Indeed RSS, Welcome to the Jungle, JobTeaser)
- **Skill Extractor Agent** : extraction NLP des compétences requises par offre
- **CV Matcher Agent** : score de matching entre offre et profil via RAG
- **Career Advisor Agent** : roadmap personnalisée et compétences manquantes
- **Cover Letter Agent** : génération de lettres de motivation personnalisées
  respectant la méthodologie ATS de Khalil Berraho

## Pipeline RAG
- **Vector store** : ChromaDB avec persistance
- **Embeddings** : sentence-transformers (all-MiniLM-L6-v2) via Ollama (nomic-embed-text)
- **Retrieval** : Hybrid search (dense ChromaDB + sparse BM25) avec Reciprocal Rank Fusion
- **Reranker** : cross-encoder/ms-marco-MiniLM pour re-scoring final
- **Base documentaire** : CV LaTeX, fiches projets, fiches expériences,
  certifications, méthodologie candidature

## Stack technique
- **Agents & LLM** : LangGraph, LangChain, Ollama (llama3.1:8b), Groq (fallback)
- **RAG** : ChromaDB, sentence-transformers, rank-bm25, cross-encoder
- **Backend** : FastAPI, SQLAlchemy async, SQLite, APScheduler
- **Frontend** : Streamlit, Plotly
- **Scraping** : httpx (APIs), feedparser (RSS), Playwright (JS sites)
- **Parsing** : PyMuPDF, pdfplumber
- **DevOps** : Docker Compose, GitHub Actions, uv
- **Dev** : Claude Code (Anthropic) — développement assisté par IA

## Sources de données
- France Travail API (ex Pôle Emploi) — offres alternance officielles
- La Bonne Alternance (beta.gouv.fr) — spécialisé alternance
- Indeed RSS — flux public
- Welcome to the Jungle — scraping Playwright
- JobTeaser — scraping Playwright (plateforme étudiants/jeunes diplômés)

## Zones géographiques ciblées
- Île-de-France (départements 75, 77, 78, 91, 92, 93, 94, 95)
- Métropole Lilloise (Lille, Lesquin, Lézennes, Villeneuve-d'Ascq,
  Roubaix, Tourcoing, Marcq-en-Barœul)

## Fonctionnalités clés
- Score de matching CV/offre (0-100) avec détail des compétences
- Roadmap d'apprentissage personnalisée (plan 6 semaines)
- Génération de CV adapté en LaTeX selon méthodologie ATS
- Génération de lettre de motivation en 4 paragraphes
- Cache des offres pour éviter les doublons (SQLite)
- Scraping planifié (APScheduler)
- Interface Streamlit avec visualisation radar des compétences

## Compétences démontrées
- Orchestration multi-agents (LangGraph, StateGraph, edges conditionnels)
- RAG avancé (hybrid search, reranking, metadata filtering)
- NLP appliqué (extraction de skills, similarity search, embeddings)
- Architecture logicielle (FastAPI, Docker, async Python)
- Web scraping (APIs REST, RSS, Playwright)
- Prompt engineering avancé (Claude Code, génération de documents LaTeX)
- DevOps (Docker Compose, GitHub Actions, uv)

## Valeur portfolio
Projet fullstack de bout en bout démontrant :
- Maîtrise complète du stack IA/Data moderne
- Capacité à concevoir une architecture logicielle complexe
- Autonomie et initiative (projet personnel en dehors des cours)
- Utilisation des outils IA de pointe (Claude Code, LangGraph, RAG)
Très différenciant pour les recruteurs en Data Science / AI Engineering.

## Liens
- GitHub : github.com/berrahokhalil/job-search-assistant
- Statut : En développement — mai 2026
