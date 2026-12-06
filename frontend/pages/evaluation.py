"""Module 6 : Evaluation Center."""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from components import api
from components.ui import model_picker, page_header, show_error

page_header("📈 Evaluation Center", "Mesurer la qualité des réponses, avec et sans RAG, sur un jeu de test.")

METRICS = {"token_f1": "F1 lexical", "semantic_sim": "Similarité sémantique", "keyword_recall": "Mots-clés",
           "refusal_correct": "Refus correct", "source_hit": "Bonne page citée"}

with st.expander("📏 Métriques utilisées et leurs limites"):
    st.markdown("""
| Métrique | Ce qu'elle mesure | Limite |
|---|---|---|
| **F1 lexical** | Recouvrement de mots avec la réponse de référence (style SQuAD) | Pénalise les reformulations correctes |
| **Similarité sémantique** | Cosinus entre embeddings réponse/référence | Deux phrases proches peuvent différer sur un chiffre clé |
| **Mots-clés** | Présence des informations essentielles attendues | Ne vérifie pas le contexte d'apparition |
| **Refus correct** | Le système refuse s'il ne sait pas, répond s'il sait | Détection du refus par motifs textuels |
| **Bonne page citée** | (RAG) une page attendue figure parmi les sources | Ne garantit pas que la réponse l'exploite bien |
| **Latence** | Temps de génération | Dépend du matériel et de la charge |

➡️ Les métriques automatiques sont des **approximations** : une **vérification humaine** (grille ci-dessous)
reste indispensable pour l'exactitude factuelle, la cohérence et la qualité linguistique.
""")

try:
    datasets = api.get("/api/evaluation/datasets")["datasets"]
    docs = api.get("/api/documents")
except api.APIError as exc:
    show_error(exc)
    st.stop()

tab_run, tab_hist = st.tabs(["▶️ Lancer une évaluation", "🗂️ Résultats et annotation"])

with tab_run:
    if not datasets:
        st.warning("Aucun jeu de test dans data/evaluation/.")
        st.stop()
    ds = st.selectbox("Jeu de test", datasets, format_func=lambda d: f"{d['title']} ({d['questions']} questions)")
    names = {d["id"]: d["filename"] for d in docs}
    default = [i for i, n in names.items() if n == ds.get("document")] or list(names)
    doc_ids = st.multiselect("Documents pour le mode RAG", list(names), default=default, format_func=names.get)
    if ds.get("document") and ds["document"] not in names.values():
        st.warning(f"Le document « {ds['document']} » n'est pas indexé : importez-le dans Document Intelligence.")
    modes = st.multiselect("Modes", ["no_rag", "rag"], default=["no_rag", "rag"],
                           format_func={"no_rag": "Sans RAG", "rag": "Avec RAG"}.get)
    provider, model = model_picker("eval")
    if st.button("Lancer l'évaluation", type="primary", disabled=not modes):
        with st.spinner(f"Évaluation de {ds['questions']} questions × {len(modes)} mode(s)… (plusieurs minutes "
                        "possibles sur CPU)"):
            try:
                out = api.post("/api/evaluation/run", json={"dataset": ds["name"], "modes": modes,
                                                            "doc_ids": doc_ids or None, "provider": provider,
                                                            "model": model})
                st.session_state.eval_run_id = out["id"]
                st.success(f"Évaluation n°{out['id']} terminée — CSV : data/evaluation/results/{out['csv']}")
            except api.APIError as exc:
                show_error(exc)

with tab_hist:
    runs = api.get("/api/evaluation/runs")
    if not runs:
        st.info("Aucune évaluation pour le moment.")
        st.stop()
    ids = [r["id"] for r in runs]
    current = st.session_state.get("eval_run_id", ids[0])
    run_id = st.selectbox("Évaluation", ids, index=ids.index(current) if current in ids else 0,
                          format_func=lambda i: next(f"n°{r['id']} — {r['model']} — {r['created_at'][:16]}"
                                                     for r in runs if r["id"] == i))
    run = api.get(f"/api/evaluation/runs/{run_id}")
    summary = run["summary"]
    label = {"no_rag": "Sans RAG", "rag": "Avec RAG"}

    st.markdown(f"**Modèle** : `{run['provider']} · {run['model']}` — **jeu** : {run['dataset']}")
    table = pd.DataFrame({label.get(m, m): {**{METRICS[k]: v[k] for k in METRICS},
                                            "Latence moy. (s)": (v["latency_ms"] or 0) / 1000,
                                            "Erreurs": v["errors"], "Questions": v["n"]}
                          for m, v in summary.items()})
    st.dataframe(table.style.format(precision=3), use_container_width=True)

    fig = go.Figure()
    for m, v in summary.items():
        fig.add_bar(name=label.get(m, m), x=list(METRICS.values()), y=[v[k] or 0 for k in METRICS])
    fig.update_layout(barmode="group", yaxis_range=[0, 1], height=380, margin=dict(t=30, b=10),
                      yaxis_title="score moyen (0–1)")
    st.plotly_chart(fig, use_container_width=True)

    df = pd.DataFrame(run["results"])
    st.markdown("#### Détail par question")
    for qid in df["id"].unique():
        rows = df[df["id"] == qid]
        first = rows.iloc[0]
        with st.expander(f"{qid} — {first['question']}"):
            st.caption(f"Référence : {first['reference'] or '(hors document : le système doit refuser)'}")
            cols = st.columns(len(rows))
            for col, (_, r) in zip(cols, rows.iterrows()):
                with col:
                    st.markdown(f"**{label.get(r['mode'], r['mode'])}**")
                    if r["error"]:
                        st.error(r["error"])
                    else:
                        st.markdown(r["answer"])
                    pages = ", ".join(map(str, r["pages"])) or "—"
                    st.caption(f"F1 {r['token_f1'] if r['token_f1'] is not None else '—'} · refus correct "
                               f"{r['refusal_correct']} · pages {pages}")

    st.markdown("#### ✍️ Annotation humaine (1 = mauvais, 5 = excellent)")
    ann = run["annotations"]
    grid = pd.DataFrame([{"clé": f"{r['id']}|{r['mode']}", "question": r["question"][:70],
                          "mode": label.get(r["mode"], r["mode"]),
                          **{c: ann.get(f"{r['id']}|{r['mode']}", {}).get(c, 3)
                             for c in ("exactitude", "pertinence", "coherence", "langue")},
                          "commentaire": ann.get(f"{r['id']}|{r['mode']}", {}).get("commentaire", "")}
                         for r in run["results"]])
    cfg = {c: st.column_config.NumberColumn(c, min_value=1, max_value=5, step=1)
           for c in ("exactitude", "pertinence", "coherence", "langue")}
    edited = st.data_editor(grid, column_config=cfg, disabled=["clé", "question", "mode"], hide_index=True,
                            use_container_width=True, key=f"grid_{run_id}")
    if st.button("Enregistrer les annotations"):
        payload = [{"key": r["clé"], **{c: int(r[c]) for c in ("exactitude", "pertinence", "coherence", "langue")},
                    "commentaire": r["commentaire"] or ""} for _, r in edited.iterrows()]
        api.put(f"/api/evaluation/runs/{run_id}/annotations", json={"annotations": payload})
        st.success("Annotations enregistrées.")
    if ann:
        hum = pd.DataFrame([{**v, "mode": label.get(k.split("|")[1], k)} for k, v in ann.items()])
        st.markdown("##### Moyennes des annotations humaines")
        st.dataframe(hum.groupby("mode")[["exactitude", "pertinence", "coherence", "langue"]].mean().round(2),
                     use_container_width=True)
