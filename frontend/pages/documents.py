"""Module 4 : Document Intelligence (RAG)."""
import streamlit as st

from components import api
from components.ui import model_picker, page_header, show_error

page_header("📄 Document Intelligence — RAG",
            "Importez un PDF, puis interrogez-le : les réponses citent les pages utilisées.")

with st.expander("Comment ça marche ? (pipeline RAG)", expanded=False):
    st.graphviz_chart("""
digraph { rankdir=LR; node [shape=box, style="rounded,filled", fillcolor="#eef2ff", fontname="Helvetica"];
  pdf [label="PDF"]; ext [label="1. Extraction\\n(PyMuPDF)"]; ch [label="2. Chunking\\n(800 car., chevauchement 150)"];
  emb [label="3. Embeddings\\n(Sentence-Transformers)"]; db [label="4. ChromaDB\\n(base vectorielle)", fillcolor="#fef3c7"];
  q [label="Question"]; qe [label="Embedding\\nquestion"]; ret [label="5. Recherche top-k\\n(similarité cosinus)"];
  llm [label="6. LLM + passages\\n(prompt augmenté)", fillcolor="#dcfce7"]; ans [label="Réponse\\n+ sources/pages"];
  pdf->ext->ch->emb->db; q->qe->ret; db->ret->llm->ans; }""")

tab_docs, tab_ask = st.tabs(["📁 Mes documents", "❓ Interroger"])

with tab_docs:
    up = st.file_uploader("Importer un PDF (20 Mo max, PDF textuel)", type=["pdf"])
    if up and st.button("Indexer le document", type="primary"):
        with st.spinner("Extraction, découpage et calcul des embeddings…"):
            try:
                doc = api.post("/api/documents", files={"file": (up.name, up.getvalue(), "application/pdf")})
                st.success(f"« {doc['filename']} » indexé : {doc['pages']} pages, {doc['chunks']} chunks.")
                if doc["injection_flags"]:
                    st.warning(f"🛡️ {doc['injection_flags']} passage(s) contiennent des formulations suspectes "
                               "(prompt injection). Ils seront signalés au modèle comme données non fiables.")
            except api.APIError as exc:
                show_error(exc)
    try:
        docs = api.get("/api/documents")
    except api.APIError as exc:
        show_error(exc)
        st.stop()
    if not docs:
        st.info("Aucun document. Astuce : le PDF de démonstration se trouve dans `data/samples/`.")
    for d in docs:
        c1, c2, c3, c4 = st.columns([4, 2, 2, 1])
        c1.markdown(f"**{d['filename']}**")
        c2.caption(f"{d['pages']} pages · {d['chunks']} chunks")
        c3.caption(f"{d['size_bytes'] / 1024:.0f} Ko" + (" · 🛡️ injection détectée" if d["injection_flags"] else ""))
        if c4.button("🗑", key=f"deldoc_{d['id']}"):
            api.delete(f"/api/documents/{d['id']}")
            st.rerun()

with tab_ask:
    docs = api.get("/api/documents")
    if not docs:
        st.info("Importez d'abord un document.")
        st.stop()
    names = {d["id"]: d["filename"] for d in docs}
    selected = st.multiselect("Documents à interroger", list(names), default=list(names),
                              format_func=names.get)
    provider, model = model_picker("rag")
    question = st.text_area("Votre question", placeholder="Ex. : Combien de jours de télétravail sont autorisés ?")
    compare = st.toggle("Comparer avec une réponse SANS RAG", value=False)
    if st.button("Poser la question", type="primary", disabled=not question.strip()):
        modes = [True, False] if compare else [True]
        cols = st.columns(len(modes))
        for col, use_rag in zip(cols, modes):
            with col:
                st.subheader("Avec RAG" if use_rag else "Sans RAG (connaissances du modèle seules)")
                with st.spinner("Génération…"):
                    try:
                        res = api.post("/api/rag/query", json={"question": question, "doc_ids": selected,
                                                               "use_rag": use_rag, "provider": provider,
                                                               "model": model})
                    except api.APIError as exc:
                        show_error(exc)
                        continue
                st.markdown(res["answer"])
                st.caption(f"{res['provider']} · {res['model']} · {res['latency_ms'] / 1000:.1f} s"
                           + ("" if res["used_llm"] else " · LLM non appelé (aucun passage pertinent)"))
                if use_rag:
                    st.markdown("**Sources utilisées**")
                    for s in res["sources"]:
                        flag = " 🛡️ passage suspect" if s["suspicious"] else ""
                        st.markdown(f'<div class="llm-source"><b>[Source {s["n"]}] {s["filename"]} — page '
                                    f'{s["page"]}</b> · score {s["score"]:.2f}{flag}<br>{s["excerpt"]}…</div>',
                                    unsafe_allow_html=True)
                    if not res["sources"]:
                        st.caption("Aucun passage au-dessus du seuil de pertinence.")
                    with st.expander("Tous les passages récupérés (avant filtrage)"):
                        st.dataframe([{"page": h["page"], "score": h["score"], "texte": h["text"][:150]}
                                      for h in res["retrieved"]], use_container_width=True)
