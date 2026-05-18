# 10 — Interface Streamlit

URL : `http://localhost:8501`

L'interface est une application Streamlit mono-fichier (`ui/app.py`)
avec 5 pages gérées via `st.sidebar.selectbox`.
Elle communique avec le backend via `httpx` (synchrone dans Streamlit).

## Navigation

```
Sidebar selectbox :
  Recherche | Offres | Detail | Stats | Profil
```

## Page : Recherche

Formulaire pour déclencher le pipeline multi-agents.

1. Champ texte : requête de recherche (défaut : "data scientist alternance")
2. Slider : score minimum pour l'affichage (0-100, défaut : 30)
3. Bouton "Lancer la recherche" → `POST /api/search`
4. Stockage du `search_id` dans `st.session_state`
5. Boucle de polling toutes les 3 secondes (`time.sleep(3)`) sur
   `GET /api/search/{id}/status`
6. Progress bar animée simulant les étapes :
   - 15% : Scraping des offres
   - 35% : Extraction des compétences
   - 60% : Matching CV via RAG
   - 80% : Génération des roadmaps
   - 95% : Rédaction des lettres
   - 100% : Terminé
7. Redirection vers **Offres** à la fin

## Page : Offres

Liste complète des offres analysées.

- Slider de filtrage par score minimum
- `GET /api/jobs?min_score={score}&limit=50`
- Code couleur :
  - Score ≥ 50 : vert (`#1D9E75`)
  - Score 30-49 : orange (`#BA7517`)
  - Score < 30 : rouge (`#993C1D`)
- Chaque offre = bloc `st.expander` avec :
  - Source, résumé LLM
  - Score affiché en grand (HTML inline)
  - Bouton "Voir détail" → stocke `selected_job_id` dans session + `st.rerun()`

## Page : Detail

Vue complète d'une offre sélectionnée depuis la page Offres.

- `GET /api/jobs/{selected_job_id}`
- Lien vers l'offre originale (si URL disponible)
- **Colonne gauche** : score avec barre de progression + résumé
- **Colonne droite** : radar chart Plotly (compétences matchées vs manquantes)
- Listes "Compétences matchées" / "Compétences manquantes"
- Roadmap d'apprentissage (si `job["roadmap"]` non vide)
- Lettre de motivation dans `st.text_area` + bouton "Copier" (`st.code`)
- Description complète dans `st.expander` (tronquée à 2000 chars)

### Radar chart (`make_radar_chart`)

```python
def make_radar_chart(matching: list, missing: list) -> go.Figure:
    # Prend les 6 premières compétences matchées + 4 premières manquantes
    # matching → valeur 1.0, missing → valeur 0.0
    # Scatterpolar avec fill="toself", couleur #7F77DD
```

## Page : Stats

Tableau de bord global (`GET /api/stats`).

- 3 métriques : offres collectées, offres analysées, score moyen
- Top 3 des meilleures correspondances avec score coloré

## Page : Profil

Gestion des documents RAG.

- `st.file_uploader` : PDF, TEX, MD, TXT
- Upload → `POST /api/ingest-cv` (multipart/form-data)
- Affichage du nombre de chunks indexés dans ChromaDB
  (connexion directe via `from rag.embedder import get_chroma_client, get_collection`)
- Répartition par `doc_type` des 20 derniers chunks

## Constantes de style CSS

```css
.metric-card {
    background: #f8f9fa;
    border-radius: 10px;
    padding: 1rem;
    border-left: 4px solid #7F77DD;  /* violet identitaire */
}
.score-high { color: #1D9E75; font-weight: bold; }  /* vert ≥50 */
.score-mid  { color: #BA7517; font-weight: bold; }  /* orange ≥30 */
.score-low  { color: #993C1D; font-weight: bold; }  /* rouge <30 */
```

## Configuration Streamlit

```python
st.set_page_config(
    page_title="Job Search Assistant",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)
```
