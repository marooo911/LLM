"""Dashboard : vue d'ensemble."""
import pandas as pd
import streamlit as st

from components import api
from components.ui import card, page_header, show_error

page_header("📊 Dashboard", "LLM Studio — plateforme d'expérimentation des Large Language Models")

h = api.health()
try:
    s = api.get("/api/stats")
except api.APIError as exc:
    show_error(exc)
    st.info("Démarrez le backend : `cd backend` puis `uvicorn app.main:app --port 8000`.")
    st.stop()
if h is None:
    st.warning("Le backend met du temps à répondre (modèle en cours de chargement ou calcul en cours). "
                "Rechargez la page dans quelques secondes.")
    st.stop()

c = st.columns(5)
c[0].metric("Conversations", s["conversations"])
c[1].metric("Messages", s["messages"])
c[2].metric("Documents indexés", s["documents"], f"{s['chunks']} chunks", delta_color="off")
c[3].metric("Évaluations", s["evaluation_runs"])
c[4].metric("Latence moyenne", f"{s['avg_latency_ms'] / 1000:.1f} s" if s["avg_latency_ms"] else "—")

st.markdown("### État des fournisseurs LLM")
cols = st.columns(3)
for col, (name, info) in zip(cols, h["providers"].items()):
    with col:
        status = "🟢 disponible" if info["available"] else "🔴 indisponible"
        models = ", ".join(f"<code>{m}</code>" for m in info["models"][:4]) or "—"
        card(f"{name} — {status}", f"Modèles : {models}")
st.caption(f"Modèle actif : **{h['runtime']['provider']} · {h['runtime']['model']}** "
           f"(température {h['runtime']['temperature']}, top-k RAG {h['runtime']['top_k']})")

left, right = st.columns(2)
with left:
    st.markdown("### Utilisation par modèle")
    if s["per_model"]:
        df = pd.DataFrame(s["per_model"]).set_index("model")
        st.bar_chart(df["answers"])
        st.dataframe(df, use_container_width=True)
    else:
        st.info("Aucune réponse générée pour l'instant.")
with right:
    st.markdown("### Dernière évaluation")
    if s["last_evaluation"]:
        lab = {"no_rag": "Sans RAG", "rag": "Avec RAG"}
        df = pd.DataFrame({lab.get(k, k): {"F1": v["token_f1"], "Sémantique": v["semantic_sim"],
                                            "Mots-clés": v["keyword_recall"], "Refus correct": v["refusal_correct"]}
                           for k, v in s["last_evaluation"].items()})
        st.bar_chart(df)
    else:
        st.info("Lancez une évaluation dans l'Evaluation Center.")

st.markdown("### Modules")
mods = [("💬 AI Chat", "Dialogue avec historique, streaming et rendu Markdown."),
        ("🧪 Prompt Lab", "Zero-shot, few-shot, rôle, instruction, CoT, templates."),
        ("📄 Document Intelligence", "RAG sur vos PDF avec citations des pages."),
        ("⚖️ Model Comparison", "GPT, BERT, T5, Llama, Mistral : architectures et tests réels."),
        ("📈 Evaluation Center", "Métriques automatiques + annotation humaine."),
        ("📚 Information Center", "Théorie : Transformer, attention, tokenization, entraînement.")]
for row in range(2):
    cols = st.columns(3)
    for col, (t, d) in zip(cols, mods[row * 3:(row + 1) * 3]):
        with col:
            card(t, d)
