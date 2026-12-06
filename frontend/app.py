"""LLM Studio – point d'entrée Streamlit (navigation latérale entre les 8 pages).

Lancement (depuis le dossier frontend/) :
    streamlit run app.py
"""
import streamlit as st

from components import api

st.set_page_config(page_title="LLM Studio", page_icon="🧠", layout="wide")

if "user_id" not in st.session_state:
    st.session_state.user_id = "demo"

pages = {
    "Accueil": [st.Page("pages/dashboard.py", title="Dashboard", icon="📊", default=True)],
    "Expérimenter": [
        st.Page("pages/chat.py", title="AI Chat", icon="💬"),
        st.Page("pages/prompt_lab.py", title="Prompt Engineering Lab", icon="🧪"),
        st.Page("pages/documents.py", title="Document Intelligence (RAG)", icon="📄"),
    ],
    "Analyser": [
        st.Page("pages/comparison.py", title="Model Comparison", icon="⚖️"),
        st.Page("pages/evaluation.py", title="Evaluation Center", icon="📈"),
    ],
    "Apprendre": [st.Page("pages/info_center.py", title="LLM Information Center", icon="📚")],
    "Système": [st.Page("pages/settings.py", title="Settings", icon="⚙️")],
}

with st.sidebar:
    st.markdown("## 🧠 LLM Studio")
    st.caption("Intelligent AI Assistant — ISAAS, Université de Sfax")
    h = api.health()
    if h:
        rt = h["runtime"]
        st.success(f"Backend connecté\n\n**{rt['provider']}** · `{rt['model']}`")
    else:
        st.error("Backend non connecté")
    st.text_input("Utilisateur", key="user_id", help="Vos conversations et documents sont isolés par utilisateur.")

st.navigation(pages).run()
