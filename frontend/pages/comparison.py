"""Module 5 : Model Comparison."""
import pandas as pd
import streamlit as st

from components import api
from components.ui import page_header, show_error

page_header("⚖️ Model Comparison",
            "Architectures comparées d'après leurs publications, puis tests réels sur les modèles disponibles.")

try:
    catalog = api.get("/api/models/catalog")["catalog"]
    h = api.health()
except api.APIError as exc:
    show_error(exc)
    st.stop()

tab_arch, tab_run, tab_bert = st.tabs(["🏗️ Architectures", "🏁 Test comparatif réel", "🔍 BERT (compréhension)"])

with tab_arch:
    df = pd.DataFrame([{"Famille": m["family"], "Architecture": m["architecture"], "Objectif d'entraînement":
                        m["objective"], "Attention": m["attention"], "Usage": m["usage"],
                        "Génératif": "Oui" if m["generative"] else "Non", "Référence": m["reference"]}
                       for m in catalog])
    st.dataframe(df, use_container_width=True, hide_index=True)
    st.graphviz_chart("""
digraph { rankdir=TB; node [shape=box, style="rounded,filled", fontname="Helvetica"];
  T [label="Transformer (Vaswani et al., 2017)", fillcolor="#e0e7ff"];
  E [label="Encoder-only\\nBERT, DistilBERT", fillcolor="#fef3c7"];
  D [label="Decoder-only\\nGPT, Llama, Mistral, Qwen", fillcolor="#dcfce7"];
  ED [label="Encoder-Decoder\\nT5, FLAN-T5, BART", fillcolor="#fce7f3"];
  T->E [label=" compréhension"]; T->D [label=" génération"]; T->ED [label=" text-to-text"]; }""")
    st.info("ℹ️ Aucun score de benchmark n'est affiché ici : les seuls chiffres de cette page sont ceux "
            "mesurés lors de vos propres exécutions (onglet « Test comparatif réel »).")

with tab_run:
    targets = []
    for prov, info in (h or {}).get("providers", {}).items():
        if info["available"]:
            targets += [f"{prov} :: {m}" for m in info["models"]]
    st.caption("Modèles exécutables détectés : " + (", ".join(targets) if targets else "aucun"))
    chosen = st.multiselect("Modèles à comparer (même question pour tous)", targets, default=targets[:3])
    question = st.text_area("Question", "Explique en deux phrases ce qu'est le mécanisme d'attention.")
    max_tokens = st.slider("Longueur maximale (tokens)", 32, 512, 160, 16)
    st.caption("💡 GPT-2 et FLAN-T5-small sont de très petits modèles non conversationnels : leurs réponses "
               "illustrent l'apport de l'instruction tuning et de la taille.")
    if st.button("Comparer", type="primary", disabled=not chosen):
        payload = {"question": question, "max_tokens": max_tokens,
                   "targets": [{"provider": t.split(" :: ")[0], "model": t.split(" :: ")[1]} for t in chosen]}
        with st.spinner("Exécution sur chaque modèle (le premier chargement peut prendre du temps)…"):
            try:
                res = api.post("/api/models/compare", json=payload)["results"]
            except api.APIError as exc:
                show_error(exc)
                st.stop()
        cols = st.columns(len(res))
        for col, r in zip(cols, res):
            with col:
                st.markdown(f"**{r['model']}**  \n`{r['provider']}`")
                if r["error"]:
                    st.error(r["error"])
                else:
                    st.markdown(r["content"])
                    st.caption(f"⏱ {r['latency_ms'] / 1000:.2f} s")
        ok = [r for r in res if not r["error"]]
        if ok:
            st.markdown("##### Latence mesurée (cette exécution)")
            st.bar_chart(pd.DataFrame({"latence (s)": [r["latency_ms"] / 1000 for r in ok]},
                                      index=[r["model"].split("/")[-1] for r in ok]))

with tab_bert:
    st.markdown("BERT est un **encodeur bidirectionnel** : il ne « discute » pas, il **comprend** le contexte "
                "des deux côtés d'un mot. Sa tâche de pré-entraînement : deviner un mot masqué.")
    text = st.text_input("Phrase avec [MASK]", "Le Machine Learning est une branche de l'[MASK] artificielle.")
    if st.button("Prédire le mot masqué"):
        with st.spinner("Chargement de DistilBERT multilingue (première fois : téléchargement ~540 Mo)…"):
            try:
                out = api.post("/api/models/fill-mask", json={"text": text})
                df = pd.DataFrame(out["result"])
                st.bar_chart(df.set_index("token")["probability"])
                st.dataframe(df, hide_index=True)
                st.caption(f"⏱ {out['latency_ms'] / 1000:.2f} s")
            except api.APIError as exc:
                show_error(exc)
