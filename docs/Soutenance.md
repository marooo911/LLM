# Préparation de la soutenance (mercredi)

Script oral détaillé : `docs/Script_Soutenance.md`.

Durée conseillée : **12 à 15 min de présentation + 5 min de démo + questions**.
Binôme : **A** = théorie, **B** = réalisation et démo. Chacun doit pouvoir répondre sur tout.

## 1. Plan des diapositives (15)

| # | Titre | Contenu | Qui | Durée |
|---|---|---|---|---|
| 1 | Page de garde | Titre, binôme, encadrant, ISAAS 2026/2027 | A | 0:20 |
| 2 | Introduction | LLMs partout depuis 2022 ; pourquoi les comprendre | A | 0:40 |
| 3 | Problématique et objectifs | Problématique + H1/H2/H3 + objectifs | A | 1:00 |
| 4 | Définition des LLMs | IA ⊃ ML ⊃ DL → LLM ; P(token suivant) | A | 1:00 |
| 5 | Architecture Transformer | Schéma du bloc ; formule de l'attention ; multi-head ; positional encoding | A | 1:30 |
| 6 | Fonctionnement d'un LLM | Tokenization → embeddings → N blocs → softmax → génération ; pré-entraînement → instruction tuning → RLHF | A | 1:20 |
| 7 | Comparaison des modèles | Tableau GPT / BERT / T5 / Llama / Mistral (encoder / decoder / encoder-decoder) | A | 1:00 |
| 8 | Technologies utilisées | FastAPI, Streamlit, Transformers, Sentence-Transformers, ChromaDB, SQLite, pytest, Docker | B | 0:40 |
| 9 | Architecture de l'application | Diagramme de composants + patron Strategy | B | 1:00 |
| 10 | Présentation des modules | 8 pages en une diapositive (captures) | B | 0:50 |
| 11 | Démonstration | (bascule vers l'application) | B | 5:00 |
| 12 | Expérimentations | Protocole avec/sans RAG, document fictif, 14 questions | B | 0:50 |
| 13 | Résultats | Tableau + graphique réels (`docs/resultats_experience.md`) | B | 1:00 |
| 14 | Limites et perspectives | Petits modèles, jeu réduit, injection non parfaite ; LoRA, OCR, hybride | A | 0:50 |
| 15 | Conclusion et références | Réponse à la problématique + 5 références clés | A | 0:40 |

## 2. Scénario de démonstration (5 min, à répéter 2 fois)

**Avant d'entrer** : lancer `lancer_demo.ps1` 5 minutes avant (il fait tout ce qui suit sauf l'indexation et l'évaluation, déjà enregistrées pour l'utilisateur « demo »).  backend et frontend lancés, PDF NovaTech déjà indexé, une évaluation déjà exécutée
(l'évaluation complète prend plusieurs minutes sur CPU), modèle déjà chargé (poser une question test).

1. **Dashboard** (20 s) : statistiques, fournisseurs disponibles.
2. **AI Chat** (40 s) : « Explique le mécanisme d'attention en 3 points. » → streaming + Markdown.
3. **Information Center → Attention** (40 s) : visualiser la matrice d'attention de « Le chat dort car il est
   fatigué. » → montrer la ligne de « il ».
4. **Prompt Lab** (50 s) : exemple « Analyse de sentiment », comparer zero-shot / few-shot / Chain-of-Thought.
   Commenter le format et la latence.
5. **Document Intelligence** (90 s) :
   - montrer le document indexé (4 pages, alerte 🛡️ injection détectée) ;
   - question : « Combien de jours de télétravail sont autorisés par semaine ? » + **comparer sans RAG** →
     sans RAG le modèle invente, avec RAG « 2 jours [Source 1], page 2 » ;
   - question sans rapport : « Quelle est la capitale du Japon ? » → similarité 0,12 < 0,30, donc
     « Information insuffisante » sans appeler le LLM (vérifié) ;
   - montrer le passage de la page 3 signalé 🛡️ (injection détectée à l'indexation).
   - **À éviter en direct** : une question hors document mais proche du sujet (« salaire du directeur de
     NovaTech ») : elle dépasse le seuil et le petit modèle ne refuse pas (limite mesurée, diapositive 13).
6. **Model Comparison** (30 s) : même question à Qwen et GPT-2 → effet de l'instruction tuning ; BERT fill-mask.
7. **Evaluation Center** (40 s) : tableau et graphique sans RAG / avec RAG, grille d'annotation humaine.

**Plan B** si un modèle est lent ou plante : montrer les résultats déjà enregistrés (Evaluation Center,
`docs/resultats_experience.md`) et des captures d'écran prêtes dans le diaporama.

## 3. Questions probables du jury et éléments de réponse

| Question | Réponse courte |
|---|---|
| Pourquoi diviser par √d_k ? | Sans cette division, les produits scalaires grandissent avec la dimension, le softmax sature et les gradients deviennent très faibles. |
| Différence entre BERT et GPT ? | BERT est un encodeur bidirectionnel entraîné à deviner des mots masqués : il sert à comprendre. GPT est un décodeur causal entraîné à prédire le token suivant : il sert à générer. |
| Pourquoi BERT n'est-il pas un chatbot ? | Il ne génère pas de séquence auto-régressivement ; il produit des représentations pour classifier ou extraire. |
| Avez-vous entraîné un LLM ? | Non. C'est impossible avec nos moyens et ce n'était pas l'objectif. Nous utilisons des modèles pré-entraînés et nous les adaptons par le prompting et le RAG. |
| Pourquoi le RAG plutôt que le fine-tuning ? | Pas de ré-entraînement, connaissances modifiables en ajoutant un PDF, sources citées, coût quasi nul. |
| Comment le RAG réduit-il les hallucinations ? | Il donne au modèle les passages pertinents, l'oblige à citer et refuse s'il ne trouve rien (seuil de similarité) sans même appeler le LLM. |
| Pourquoi ChromaDB plutôt que FAISS ? | ChromaDB est persistante et gère les métadonnées (page, propriétaire) : on peut citer la page et filtrer par utilisateur. |
| Pourquoi un modèle d'embeddings multilingue ? | Nos textes sont en français ; un modèle uniquement anglais retrouverait moins bien les passages. |
| Comment protégez-vous contre la prompt injection ? | Contexte balisé et déclaré comme données, consigne d'ignorer les instructions qu'il contient, détection heuristique et signalement. Ce n'est pas parfait : une reformulation peut passer. |
| Pourquoi pas LangChain ? | Pour maîtriser et expliquer chaque étape du pipeline et limiter les dépendances. |
| Que signifie la température ? | Elle divise les logits avant le softmax. Une valeur basse rend la génération plus déterministe, une valeur haute la rend plus variée. |
| Limites de vos métriques ? | Le F1 lexical pénalise les reformulations, la similarité sémantique ignore un chiffre faux. D'où la grille humaine. |
| Comment changer de modèle ? | Dans la page Settings ou dans `.env`. L'interface `LLMProvider` (patron Strategy) isole le reste du code. |
| Vos résultats sont-ils généralisables ? | Non : un seul document et 14 questions. Ils sont indicatifs ; il faudrait un benchmark plus large. |

## 4. Check-list de la veille

- [ ] `python -m pytest` → tout est vert
- [x] `python scripts/run_experiment.py` → résultats copiés dans le rapport et la diapositive 13 (exécution du 07/12/2026)
- [ ] Captures d'écran des 8 pages dans le diaporama
- [ ] Noms, encadrant et date complétés dans le rapport et la page de garde
- [ ] Démo répétée deux fois, chronométrée
- [ ] Le PC branché sur secteur ; modèles déjà téléchargés (pas de dépendance au Wi-Fi)
