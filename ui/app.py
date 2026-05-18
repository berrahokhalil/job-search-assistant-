"""Interface Streamlit — tableau de bord pour visualiser et interagir avec le job search assistant."""

from __future__ import annotations

import time
from collections import Counter

import httpx
import plotly.graph_objects as go
import streamlit as st

API_URL = "http://localhost:8000"

st.set_page_config(
    page_title="Job Search Assistant",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
.metric-card {
    background: #f8f9fa;
    border-radius: 10px;
    padding: 1rem;
    text-align: center;
    border-left: 4px solid #7F77DD;
}
.score-high { color: #1D9E75; font-weight: bold; }
.score-mid  { color: #BA7517; font-weight: bold; }
.score-low  { color: #993C1D; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

# ── Sidebar navigation ────────────────────────────────────────────────────────
page = st.sidebar.selectbox(
    "Navigation",
    ["Recherche", "Offres", "Detail", "Stats", "Profil"]
)
st.sidebar.markdown("---")
st.sidebar.markdown("**Job Search Assistant**")
st.sidebar.markdown("*Multi-agent RAG — Khalil Berraho*")


def get_score_color(score: float) -> str:
    """Retourne la classe CSS selon le score."""
    if score >= 50:
        return "score-high"
    if score >= 30:
        return "score-mid"
    return "score-low"


def make_radar_chart(matching: list, missing: list) -> go.Figure:
    """Génère un radar chart compétences matchées vs manquantes."""
    all_skills = matching[:6] + missing[:4]
    values = [1.0] * len(matching[:6]) + [0.0] * len(missing[:4])
    if not all_skills:
        return go.Figure()
    values += [values[0]]
    all_skills += [all_skills[0]]
    fig = go.Figure(go.Scatterpolar(
        r=values, theta=all_skills, fill="toself",
        line_color="#7F77DD", fillcolor="rgba(127,119,221,0.3)"
    ))
    fig.update_layout(
        polar=dict(radialaxis=dict(visible=False, range=[0, 1])),
        showlegend=False, height=300, margin=dict(l=40, r=40, t=40, b=40)
    )
    return fig


# ── Page: Recherche ───────────────────────────────────────────────────────────
if page == "Recherche":
    st.title("Job Search Assistant")
    st.markdown("*Systeme multi-agents RAG — Alternances IA/Data IDF + Lille*")
    st.markdown("---")

    col1, col2 = st.columns([3, 1])
    with col1:
        query = st.text_input(
            "Requete de recherche",
            value="data scientist alternance",
            placeholder="data scientist, machine learning, NLP...",
        )
    with col2:
        min_score = st.slider("Score minimum", 0, 100, 30)

    if st.button("Lancer la recherche", type="primary", use_container_width=True):
        with st.spinner("Demarrage du pipeline multi-agents..."):
            try:
                resp = httpx.post(
                    f"{API_URL}/api/search",
                    json={"query": query, "min_score": min_score},
                    timeout=10,
                )
                data = resp.json()
                search_id = data["search_id"]
                st.session_state["search_id"] = search_id
                st.session_state["searching"] = True
            except Exception as e:
                st.error(f"Erreur de connexion a l'API : {e}")

    if st.session_state.get("searching"):
        search_id = st.session_state["search_id"]
        progress = st.progress(0)
        status_text = st.empty()
        steps = [
            (15, "Scraping des offres France Travail..."),
            (35, "Extraction des competences (LLM)..."),
            (60, "Matching CV via RAG..."),
            (80, "Generation des roadmaps..."),
            (95, "Redaction des lettres de motivation..."),
        ]
        step_idx = 0
        while True:
            try:
                resp = httpx.get(f"{API_URL}/api/search/{search_id}/status", timeout=5)
                status = resp.json()
            except Exception:
                time.sleep(2)
                continue

            if step_idx < len(steps):
                pct, msg = steps[step_idx]
                progress.progress(pct)
                status_text.info(msg)
                step_idx += 1

            if status["status"] == "done":
                progress.progress(100)
                status_text.success(
                    f"{status['job_count']} offres analysees ! "
                    "Rendez-vous dans **Offres**."
                )
                st.session_state["searching"] = False
                break
            elif status["status"] == "error":
                status_text.error(f"Erreur : {status['message']}")
                st.session_state["searching"] = False
                break
            time.sleep(3)


# ── Page: Offres ──────────────────────────────────────────────────────────────
elif page == "Offres":
    st.title("Offres analysees")
    min_score = st.slider("Filtrer par score minimum", 0, 100, 0)

    try:
        resp = httpx.get(
            f"{API_URL}/api/jobs",
            params={"min_score": min_score, "limit": 50},
            timeout=10,
        )
        jobs = resp.json()
    except Exception as e:
        st.error(f"API non accessible : {e}")
        jobs = []

    if not jobs:
        st.info("Aucune offre trouvee. Lancez une recherche d'abord.")
    else:
        st.markdown(f"**{len(jobs)} offres trouvees**")
        for job in jobs:
            score = job.get("match_score")
            score_str = f"{score:.0f}/100" if score is not None else "N/A"
            icon = "🟢" if score and score >= 50 else "🟡" if score and score >= 30 else "🔴"

            with st.expander(
                f"{icon} {job['title']} — {job['company']} ({job['location']})"
            ):
                col1, col2, col3 = st.columns([2, 1, 1])
                with col1:
                    st.markdown(f"**Source** : {job['source']}")
                    if job.get("summary"):
                        st.markdown(f"*{job['summary']}*")
                with col2:
                    color = get_score_color(score) if score is not None else "score-low"
                    st.markdown(
                        f"<div class='{color}' style='font-size:2rem'>{score_str}</div>",
                        unsafe_allow_html=True,
                    )
                with col3:
                    if st.button("Voir detail", key=f"detail_{job['id']}"):
                        st.session_state["selected_job_id"] = job["id"]
                        st.rerun()


# ── Page: Detail ──────────────────────────────────────────────────────────────
elif page == "Detail":
    job_id = st.session_state.get("selected_job_id")
    if not job_id:
        st.info("Selectionnez une offre depuis la page **Offres**.")
    else:
        try:
            resp = httpx.get(f"{API_URL}/api/jobs/{job_id}", timeout=10)
            job = resp.json()
        except Exception as e:
            st.error(f"Erreur : {e}")
            job = None

        if job:
            score = job.get("match_score")
            st.title(job["title"])
            st.markdown(f"**{job['company']}** — {job['location']} — `{job['source']}`")
            if job.get("url"):
                st.markdown(f"[Voir l'offre originale]({job['url']})")
            st.markdown("---")

            col1, col2 = st.columns([1, 1])
            with col1:
                st.markdown("### Score de matching")
                if score is not None:
                    color_hex = (
                        "#1D9E75" if score >= 50
                        else "#BA7517" if score >= 30
                        else "#993C1D"
                    )
                    st.markdown(
                        f"<div style='font-size:3rem;font-weight:bold;color:{color_hex}'>"
                        f"{score:.1f}/100</div>",
                        unsafe_allow_html=True,
                    )
                    st.progress(int(score))
                if job.get("summary"):
                    st.info(job["summary"])

            with col2:
                st.markdown("### Competences")
                fig = make_radar_chart(
                    job.get("matching_skills", []),
                    job.get("missing_skills", []),
                )
                st.plotly_chart(fig, use_container_width=True)

            col3, col4 = st.columns(2)
            with col3:
                if job.get("matching_skills"):
                    st.markdown("**Competences matchees**")
                    for s in job["matching_skills"]:
                        st.markdown(f"- {s}")
            with col4:
                if job.get("missing_skills"):
                    st.markdown("**Competences manquantes**")
                    for s in job["missing_skills"]:
                        st.markdown(f"- {s}")

            if job.get("roadmap"):
                st.markdown("---")
                st.markdown("### Roadmap d'apprentissage (6 semaines)")
                st.markdown(job["roadmap"])

            if job.get("cover_letter"):
                st.markdown("---")
                st.markdown("### Lettre de motivation generee")
                st.text_area(
                    "Lettre (score >= 50)", job["cover_letter"],
                    height=300, key="cover_letter_text",
                )
                if st.button("Copier la lettre"):
                    st.code(job["cover_letter"])

            if job.get("raw_description"):
                with st.expander("Description complete de l'offre"):
                    st.markdown(job["raw_description"][:2000])


# ── Page: Stats ───────────────────────────────────────────────────────────────
elif page == "Stats":
    st.title("Tableau de bord")
    try:
        stats = httpx.get(f"{API_URL}/api/stats", timeout=10).json()
    except Exception as e:
        st.error(f"API non accessible : {e}")
        stats = {}

    if stats:
        c1, c2, c3 = st.columns(3)
        c1.metric("Offres collectees", stats.get("total_jobs", 0))
        c2.metric("Offres analysees", stats.get("analyzed_jobs", 0))
        c3.metric("Score moyen", f"{stats.get('avg_score', 0):.1f}/100")

        if stats.get("top_matches"):
            st.markdown("### Top 3 matches")
            for m in stats["top_matches"]:
                st.markdown(
                    f"**{m['title']}** @ {m['company']} — "
                    f"<span class='score-high'>{m['score']:.1f}/100</span>",
                    unsafe_allow_html=True,
                )


# ── Page: Profil ──────────────────────────────────────────────────────────────
elif page == "Profil":
    st.title("Mon profil RAG")
    st.markdown("Gerez les documents indexes dans votre base de connaissances.")

    uploaded = st.file_uploader(
        "Ajouter un document (CV, projet, certification...)",
        type=["pdf", "tex", "md", "txt"],
    )
    if uploaded:
        with st.spinner("Ingestion en cours..."):
            try:
                resp = httpx.post(
                    f"{API_URL}/api/ingest-cv",
                    files={"file": (uploaded.name, uploaded.getvalue())},
                    timeout=60,
                )
                st.success(resp.json()["message"])
            except Exception as e:
                st.error(f"Erreur : {e}")

    st.markdown("---")
    st.markdown("### Documents indexes dans ChromaDB")
    try:
        from rag.embedder import get_chroma_client, get_collection
        client = get_chroma_client()
        col = get_collection(client)
        count = col.count()
        st.metric("Chunks dans ChromaDB", count)

        results = col.get(limit=20, include=["metadatas"])
        if results["metadatas"]:
            types = Counter(m.get("doc_type", "unknown") for m in results["metadatas"])
            for dtype, cnt in sorted(types.items()):
                st.markdown(f"- **{dtype}** : {cnt} chunks (sample)")
    except Exception as e:
        st.warning(f"ChromaDB info unavailable : {e}")
