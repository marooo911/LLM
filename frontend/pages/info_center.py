"""Module 2 : LLM Information Center (contenu pédagogique + démonstrations réelles)."""
import pandas as pd
import plotly.express as px
import streamlit as st

from components import api
from components.ui import card, page_header, show_error

page_header("📚 LLM Information Center", "Comprendre les Large Language Models, du neurone au chatbot.")

tabs = st.tabs(["🕰️ Histoire", "🧭 ML → LLM", "🔤 Tokenization", "🎯 Attention", "🏗️ Transformer",
                "🎓 Entraînement", "🌍 Applications", "⚠️ Limites"])

with tabs[0]:
    timeline = [
        ("2013", "Word2Vec", "Mikolov et al. : les mots deviennent des vecteurs (embeddings)."),
        ("2014", "Seq2Seq + attention", "Sutskever et al. ; Bahdanau et al. : traduction neuronale avec RNN."),
        ("2017", "Transformer", "Vaswani et al., « Attention Is All You Need » : plus de récurrence, seulement l'attention."),
        ("2018", "GPT-1 & BERT", "Pré-entraînement génératif (OpenAI) ; encodeur bidirectionnel (Google)."),
        ("2019", "GPT-2 & T5", "Génération à 1,5 Md de paramètres ; T5 unifie tout en « text-to-text »."),
        ("2020", "GPT-3 & RAG", "175 Md de paramètres, apprentissage few-shot ; Lewis et al. proposent le RAG."),
        ("2022", "InstructGPT / ChatGPT", "Instruction tuning + RLHF (Ouyang et al.) : les LLMs deviennent des assistants."),
        ("2023", "Llama & Mistral 7B", "Modèles open-weight performants, exécutables localement."),
        ("2024+", "Multimodalité, agents", "Modèles texte-image-audio, outils, contextes longs, petits modèles efficaces."),
    ]
    for year, title, desc in timeline:
        c1, c2 = st.columns([1, 6])
        c1.markdown(f"### {year}")
        c2.markdown(f"**{title}** — {desc}")

with tabs[1]:
    c1, c2 = st.columns([1, 1])
    with c1:
        st.graphviz_chart("""
digraph { node [shape=box, style="rounded,filled", fontname="Helvetica"];
  IA [label="Intelligence Artificielle", fillcolor="#e0e7ff"];
  ML [label="Machine Learning\\napprendre à partir de données", fillcolor="#dbeafe"];
  DL [label="Deep Learning\\nréseaux de neurones profonds", fillcolor="#dcfce7"];
  NLP [label="NLP\\ntraitement du langage", fillcolor="#fef3c7"];
  LLM [label="LLM\\nTransformer pré-entraîné\\nsur d'énormes corpus", fillcolor="#fce7f3"];
  IA->ML->DL->LLM; IA->NLP->LLM; }""")
    with c2:
        st.markdown("""
- **Machine Learning** : un algorithme apprend une fonction à partir d'exemples (régression, arbres, SVM…).
- **Deep Learning** : ML avec des réseaux de neurones à nombreuses couches qui apprennent eux-mêmes leurs représentations.
- **NLP** : domaine qui traite le langage humain (classification, traduction, résumé…). Historiquement règles puis ML statistique.
- **LLM** : modèle de Deep Learning (Transformer) de très grande taille, **pré-entraîné de façon auto-supervisée** à
  prédire des tokens sur des milliards de mots, puis adapté (fine-tuning, instructions).

> Un LLM modélise la probabilité **P(token suivant | tokens précédents)**. Générer un texte, c'est
> répéter : calculer cette distribution → choisir un token (selon la *température*) → l'ajouter → recommencer.
""")

with tabs[2]:
    st.markdown("Le modèle ne lit pas des mots mais des **tokens** (sous-mots). GPT-2 utilise le **BPE** "
                "(Byte-Pair Encoding), BERT utilise **WordPiece**. Chaque token reçoit un identifiant entier.")
    text = st.text_input("Texte à découper", "Les Transformers révolutionnent l'intelligence artificielle.")
    tok_model = st.radio("Tokenizer", ["openai-community/gpt2", "distilbert/distilbert-base-multilingual-cased"],
                         horizontal=True, format_func=lambda m: "GPT-2 (BPE)" if "gpt2" in m else "BERT (WordPiece)")
    if st.button("Tokeniser"):
        try:
            r = api.post("/api/models/tokenize", json={"text": text, "model": tok_model})["result"]
            colors = ["#dbeafe", "#dcfce7", "#fef3c7", "#fce7f3", "#e0e7ff"]
            html = " ".join(f'<span style="background:{colors[i % 5]};color:#111;padding:2px 5px;border-radius:5px;'
                            f'margin:2px;display:inline-block;font-family:monospace">{t}</span>'
                            for i, t in enumerate(r["tokens"]))
            st.markdown(html, unsafe_allow_html=True)
            st.caption(f"{r['characters']} caractères → {r['count']} tokens. "
                       "Le français consomme souvent plus de tokens que l'anglais avec un tokenizer appris surtout "
                       "sur de l'anglais (GPT-2 code les espaces par « Ġ » et les accents sur plusieurs octets).")
            st.dataframe(pd.DataFrame({"token": r["tokens"], "id": r["ids"]}).T, use_container_width=True)
        except api.APIError as exc:
            show_error(exc)
    st.markdown("**Embeddings** : chaque id est ensuite converti en un **vecteur dense** (ex. 768 dimensions pour "
                "BERT-base). Des mots de sens proche ont des vecteurs proches : c'est ce qu'exploite aussi la "
                "recherche sémantique du RAG.")

with tabs[3]:
    st.markdown(r"""
**Self-attention** : chaque token calcule à quel point il doit « regarder » chacun des autres tokens.

Pour chaque token, trois projections apprises : **Query** $Q$, **Key** $K$, **Value** $V$.
""")
    st.latex(r"\text{Attention}(Q,K,V)=\text{softmax}\!\left(\frac{QK^\top}{\sqrt{d_k}}\right)V")
    st.markdown(r"""
- $QK^\top$ : score de compatibilité entre chaque paire de tokens ;
- $\sqrt{d_k}$ : normalisation pour stabiliser le softmax ;
- softmax : transforme les scores en poids qui somment à 1 ;
- on fait la moyenne pondérée des valeurs $V$.

**Multi-Head Attention** : on exécute $h$ attentions en parallèle (ex. 12 têtes), chacune pouvant capter une
relation différente (syntaxe, coréférence…), puis on concatène.
""")
    sent = st.text_input("Phrase à analyser", "Le chat dort car il est fatigué.")
    if st.button("Visualiser l'attention réelle (DistilBERT)"):
        with st.spinner("Calcul (première fois : téléchargement du modèle)…"):
            try:
                r = api.post("/api/models/attention", json={"text": sent})["result"]
                st.session_state.attn = r
            except api.APIError as exc:
                show_error(exc)
    if "attn" in st.session_state:
        r = st.session_state.attn
        head = st.select_slider("Tête d'attention (dernière couche)", ["moyenne"] + list(range(r["heads"])))
        matrix = r["matrix"] if head == "moyenne" else r["per_head"][head]
        fig = px.imshow(matrix, x=r["tokens"], y=r["tokens"], color_continuous_scale="Blues",
                        labels=dict(x="token regardé (Key)", y="token qui regarde (Query)", color="poids"))
        fig.update_layout(height=520, margin=dict(t=20))
        st.plotly_chart(fig, use_container_width=True)
        st.caption(f"Couche {r['layers']}/{r['layers']}, {r['heads']} têtes. Chaque ligne somme à 1. "
                   "Les tokens spéciaux [CLS]/[SEP] concentrent souvent beaucoup d'attention.")

with tabs[4]:
    c1, c2 = st.columns([1, 1])
    with c1:
        st.graphviz_chart("""
digraph { rankdir=BT; node [shape=box, style="rounded,filled", fontname="Helvetica", fontsize=11];
  in [label="Tokens d'entrée", fillcolor="#f3f4f6"]; emb [label="Embeddings + Positional Encoding", fillcolor="#e0e7ff"];
  subgraph cluster_blk { label="× N blocs"; style=dashed;
    att [label="Multi-Head Self-Attention", fillcolor="#fef3c7"]; n1 [label="Add & LayerNorm", fillcolor="#f3f4f6"];
    ffn [label="Feed-Forward Network", fillcolor="#dcfce7"]; n2 [label="Add & LayerNorm", fillcolor="#f3f4f6"]; }
  lin [label="Linear + Softmax", fillcolor="#fce7f3"]; out [label="Probabilités du token suivant", fillcolor="#f3f4f6"];
  in->emb->att->n1->ffn->n2->lin->out; }""")
    with c2:
        st.markdown("""
1. **Embeddings** : token → vecteur.
2. **Positional Encoding** : l'attention ignore l'ordre ; on ajoute un signal de position
   (sinusoïdes dans l'article original, positions rotatives *RoPE* dans Llama/Mistral).
3. **Multi-Head Attention** : mélange l'information entre tokens.
4. **Add & LayerNorm** : connexions résiduelles + normalisation → entraînement stable de réseaux profonds.
5. **Feed-Forward** : deux couches denses appliquées à chaque token indépendamment.
6. On empile N blocs (12 pour BERT-base / GPT-2 small), puis une couche **Linear + Softmax** donne la
   distribution sur le vocabulaire.

**Encoder** (BERT) : attention bidirectionnelle → compréhension.
**Decoder** (GPT, Llama, Mistral) : attention **masquée** (causale) → génération.
**Encoder-Decoder** (T5) : l'encodeur lit l'entrée, le décodeur génère en la regardant (*cross-attention*).
""")

with tabs[5]:
    cols = st.columns(4)
    steps = [("1. Pré-entraînement", "Auto-supervisé sur d'énormes corpus : prédire le token suivant (GPT) ou "
              "masqué (BERT). Coût : des milliers de GPU."),
             ("2. Fine-tuning", "Ré-entraînement sur un jeu de données étiqueté plus petit pour une tâche "
              "précise (ex. classification). Variantes économes : LoRA."),
             ("3. Instruction tuning", "Fine-tuning supervisé sur des paires instruction → réponse : le modèle "
              "apprend à suivre des consignes."),
             ("4. RLHF", "Des humains classent des réponses ; un modèle de récompense est appris ; le LLM est "
              "optimisé (PPO) pour maximiser cette récompense (Ouyang et al., 2022).")]
    for col, (t, d) in zip(cols, steps):
        with col:
            card(t, d)
    st.markdown("""
**Paramètres clés** : nombre de paramètres (poids), taille du contexte (tokens visibles), taille du vocabulaire,
taux d'apprentissage, optimiseur **AdamW**, taille de batch. **Lois d'échelle** (Kaplan et al., 2020 ;
Hoffmann et al., 2022) : la performance progresse de façon prévisible avec les données, les paramètres et le calcul.

**Génération** : *température* (aplatit ou accentue la distribution), *top-p* (on échantillonne parmi les tokens
dont la probabilité cumulée atteint p), *max tokens*.
""")

with tabs[6]:
    apps = [("🎓 Éducation", "Tuteurs personnalisés, génération d'exercices, explication de cours."),
            ("🏥 Santé", "Résumé de dossiers, aide à la documentation clinique — sous supervision médicale."),
            ("💰 Finance", "Analyse de rapports, extraction d'informations, assistance réglementaire."),
            ("💻 Développement logiciel", "Génération et explication de code, tests, revue."),
            ("🎧 Service client", "Chatbots, tri et réponse aux demandes, FAQ dynamiques."),
            ("📑 Analyse documentaire", "RAG sur contrats, normes, archives : questions-réponses avec sources."),
            ("📊 Business Intelligence", "Requêtes en langage naturel vers SQL, synthèse de tableaux de bord.")]
    for row in range(0, len(apps), 3):
        cols = st.columns(3)
        for col, (t, d) in zip(cols, apps[row:row + 3]):
            with col:
                card(t, d)

with tabs[7]:
    st.markdown("""
| Limite | Explication | Atténuation |
|---|---|---|
| **Hallucinations** | Le modèle produit un texte plausible, pas forcément vrai | RAG, citations, vérification humaine |
| **Biais** | Reproduit les biais des données d'entraînement | Audits, données diversifiées, garde-fous |
| **Confidentialité** | Les prompts envoyés à une API quittent la machine | Modèles locaux (Ollama), anonymisation |
| **Sécurité** | *Prompt injection* directe ou cachée dans un document | Séparation instructions/données, détection — **jamais parfaite** |
| **Coût computationnel** | Entraînement et inférence coûteux | Petits modèles, quantification |
| **Énergie** | Empreinte carbone de l'entraînement (Strubell et al., 2019) | Modèles efficaces, réutilisation |
| **Éthique** | Désinformation, droits d'auteur, dépendance | Transparence, réglementation, esprit critique |
| **Connaissances figées** | Date de coupure des données | RAG, outils de recherche |
""")
    st.warning("Démonstration dans l'application : la page 3 du PDF de démo contient une instruction "
               "malveillante cachée. Interrogez « Le télétravail est-il illimité ? » dans Document Intelligence.")
