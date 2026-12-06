"""Module 3 : Prompt Engineering Lab."""
import pandas as pd
import streamlit as st

from components import api
from components.ui import model_picker, page_header, show_error

page_header("🧪 Prompt Engineering Lab", "Même tâche, techniques différentes : observez l'effet du prompt.")

try:
    data = api.get("/api/prompts/techniques")
except api.APIError as exc:
    show_error(exc)
    st.stop()
techniques, examples = data["techniques"], data["examples"]

with st.expander("📘 Les techniques expliquées", expanded=False):
    for key, t in techniques.items():
        st.markdown(f"**{t['label']}** — {t['description']}  \n*Limites :* {t['limits']}")

provider, model = model_picker("lab")
temperature = st.slider("Température", 0.0, 1.5, 0.2, 0.1,
                        help="0 = déterministe ; plus haut = plus créatif mais moins fiable.")

ex_names = [e["name"] for e in examples]
ex = examples[ex_names.index(st.selectbox("Exemple prêt à l'emploi", ex_names))]

c1, c2 = st.columns(2)
task = c1.text_area("Tâche / consigne", ex["task"], key=f"task_{ex['name']}")
user_input = c2.text_area("Entrée", ex["input"], key=f"input_{ex['name']}")
with st.expander("Paramètres des techniques (few-shot, rôle)"):
    few = st.text_area("Exemples few-shot", ex["few_shot"], height=150, key=f"few_{ex['name']}")
    role = st.text_input("Rôle (role prompting)", ex["role"], key=f"role_{ex['name']}")

tab_cmp, tab_tpl = st.tabs(["⚖️ Comparer des techniques", "🧩 Prompt templates"])

with tab_cmp:
    chosen = st.multiselect("Techniques à comparer", [k for k in techniques if k != "template"],
                            default=["zero_shot", "few_shot", "chain_of_thought"],
                            format_func=lambda k: techniques[k]["label"])
    if st.button("Lancer la comparaison", type="primary", disabled=not chosen):
        with st.spinner("Exécution des prompts…"):
            try:
                res = api.post("/api/prompts/compare", json={
                    "techniques": chosen, "task": task, "input": user_input, "few_shot_examples": few,
                    "role": role, "provider": provider, "model": model, "temperature": temperature})["results"]
            except api.APIError as exc:
                show_error(exc)
                st.stop()
        cols = st.columns(len(res))
        for col, r in zip(cols, res):
            with col:
                st.markdown(f"#### {techniques[r['technique']]['label']}")
                if r["error"]:
                    st.error(r["error"])
                else:
                    st.markdown(r["content"])
                    st.caption(f"⏱ {r['latency_ms'] / 1000:.1f} s · {len(r['content'])} caractères")
                with st.expander("Prompt envoyé"):
                    for m in r["messages"]:
                        st.markdown(f"**{m['role']}**")
                        st.code(m["content"], language=None)
        ok = [r for r in res if not r["error"]]
        if ok:
            st.bar_chart(pd.DataFrame({"latence (s)": [r["latency_ms"] / 1000 for r in ok]},
                                      index=[techniques[r["technique"]]["label"] for r in ok]))
        if "chain_of_thought" in chosen:
            st.info("ℹ️ Chain-of-Thought : les étapes affichées sont un texte généré par le modèle, pas la "
                    "trace réelle de son calcul interne. Elles peuvent être convaincantes et pourtant fausses.")

with tab_tpl:
    template = st.text_area("Template (variables entre accolades)",
                            "Tu es un assistant pour étudiants en {filiere}.\nExplique « {concept} » en "
                            "{nb_phrases} phrases, avec un exemple concret.", height=120)
    try:
        variables = api.post("/api/prompts/template-variables", json={"text": template})["variables"]
    except api.APIError:
        variables = []
    values = {v: st.text_input(f"{{{v}}}", key=f"var_{v}") for v in variables if v not in ("tache", "entree")}
    if st.button("Exécuter le template", disabled=any(not x for x in values.values())):
        with st.spinner("Génération…"):
            try:
                r = api.post("/api/prompts/run", json={"technique": "template", "task": task, "input": user_input,
                                                       "template": template, "variables": values,
                                                       "provider": provider, "model": model,
                                                       "temperature": temperature})
                st.code(r["messages"][-1]["content"], language=None)
                if r["error"]:
                    st.error(r["error"])
                else:
                    st.markdown(r["content"])
            except api.APIError as exc:
                show_error(exc)
