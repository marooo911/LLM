---
title: "LLM Studio : conception et réalisation d'une plateforme d'expérimentation des Large Language Models"
subtitle: "Architecture Transformer, Prompt Engineering et Retrieval-Augmented Generation"
---

**Université de Sfax — Institut Supérieur d'Administration des Affaires de Sfax (ISAAS)**
3ème année Licence en Informatique de Gestion — parcours Business Intelligence
Module : Machine Learning — Année universitaire 2026/2027

Réalisé par : [Nom Prénom 1] et [Nom Prénom 2]
Encadré par : [Nom de l'enseignant(e)]

---

## Remerciements

Nous remercions [Nom de l'enseignant(e)] pour son encadrement et ses conseils tout au long de ce projet,
ainsi que l'ensemble du corps enseignant de l'ISAAS.

## Résumé

Les Large Language Models (LLMs) se sont imposés depuis 2017 comme la technologie centrale du traitement
automatique du langage. Ce projet poursuit deux objectifs : comprendre leur fonctionnement (architecture
Transformer, mécanisme d'attention, tokenization, embeddings, pré-entraînement et alignement) et le démontrer
à travers **LLM Studio**, une application web développée en Python (FastAPI, Streamlit). L'application
intègre un assistant conversationnel, un laboratoire de Prompt Engineering, un système de
Retrieval-Augmented Generation (RAG) sur documents PDF, un module de comparaison de modèles et un module
d'évaluation. Une expérience compare les réponses d'un petit modèle exécuté localement avec et sans RAG sur un
document fictif ; elle montre l'effet de l'ancrage documentaire sur l'exactitude et sur la capacité du système à
reconnaître l'absence d'information, ainsi que ses limites.

**Mots-clés** : Large Language Models, Transformer, Self-Attention, Prompt Engineering, RAG, embeddings,
base vectorielle, évaluation, NLP.

## Abstract

Large Language Models (LLMs) have become the core technology of natural language processing. This project
studies how they work (Transformer architecture, attention, tokenization, embeddings, pre-training and
alignment) and demonstrates it through **LLM Studio**, a Python web application (FastAPI, Streamlit) offering a
chat assistant, a prompt engineering lab, Retrieval-Augmented Generation over PDF documents, model comparison
and an evaluation center. An experiment compares a small local model's answers with and without RAG.

**Keywords** : LLM, Transformer, attention, prompt engineering, RAG, embeddings, vector database, evaluation.

---

## Introduction générale

Depuis la publication de l'architecture Transformer (Vaswani et al., 2017), les modèles de langage ont connu
une progression rapide : BERT (2018) pour la compréhension, la famille GPT pour la génération, puis des
assistants conversationnels grand public à partir de 2022. Ces modèles sont désormais utilisés dans
l'éducation, la santé, la finance, le développement logiciel ou l'analyse documentaire.

Leur fonctionnement reste pourtant souvent perçu comme une « boîte noire », et leurs défauts sont connus :
réponses inventées (*hallucinations*), biais, coût de calcul, risques de sécurité.

**Problématique.** *Comment les LLMs, fondés sur l'architecture Transformer, parviennent-ils à comprendre et à
générer du langage, et dans quelle mesure des techniques d'adaptation sans ré-entraînement — le Prompt
Engineering et le RAG — améliorent-elles la pertinence et la fiabilité de leurs réponses dans un environnement
aux ressources matérielles limitées ?*

**Hypothèses.**
- H1 : sur des questions portant sur un document, les réponses avec RAG sont plus exactes que sans RAG.
- H2 : avec RAG, le système signale plus souvent l'absence d'information au lieu d'inventer.
- H3 : la formulation du prompt (few-shot, instructions) influence le respect du format attendu.

**Plan.** Les chapitres 1 à 8 présentent l'étude théorique ; le chapitre 9 décrit la réalisation et les
expérimentations ; le chapitre 10 conclut.

---

## Chapitre 1 — Introduction aux LLMs

### 1.1 Définition
Un **modèle de langage** estime la probabilité d'une séquence de mots, ou de façon équivalente la probabilité
du mot suivant sachant les précédents : $P(w_t \mid w_1, \dots, w_{t-1})$. Un **Large Language Model** est un
modèle de langage fondé sur un réseau de neurones Transformer comportant de très nombreux paramètres
(de centaines de millions à des centaines de milliards), pré-entraîné de manière **auto-supervisée** sur de très
grands corpus textuels. L'adjectif « large » renvoie à la fois à la taille du modèle, au volume de données et à
la quantité de calcul utilisés.

### 1.2 Historique
| Période | Étape |
|---|---|
| 1950–1990 | Approches symboliques à base de règles ; modèles statistiques n-grammes |
| 2003 | Modèle de langage neuronal (Bengio et al.) |
| 2013 | Word2Vec (Mikolov et al.) : représentations vectorielles denses des mots |
| 2014–2015 | Réseaux récurrents (LSTM) encodeur-décodeur et mécanisme d'attention (Bahdanau et al.) |
| 2017 | Transformer (Vaswani et al.) : l'attention seule, sans récurrence |
| 2018 | GPT (Radford et al.) et BERT (Devlin et al.) : pré-entraînement puis adaptation |
| 2019 | GPT-2, T5 (Raffel et al.) |
| 2020 | GPT-3 (Brown et al.) : apprentissage *few-shot* ; RAG (Lewis et al.) |
| 2022 | InstructGPT (Ouyang et al.) : instruction tuning et RLHF ; assistants conversationnels |
| 2023–2024 | Modèles open-weight (Llama, Mistral, Qwen), exécution locale, multimodalité |

### 1.3 Évolution
Trois tendances : (1) l'augmentation de l'échelle, dont l'effet sur la performance suit des **lois d'échelle**
(Kaplan et al., 2020 ; Hoffmann et al., 2022) ; (2) le passage de modèles spécialisés à des modèles généralistes
adaptés par instructions ; (3) la démocratisation par des modèles ouverts plus petits et quantifiés.

### 1.4 Domaines d'utilisation
Génération et résumé de texte, traduction, question-réponse, assistants conversationnels, génération de code,
extraction d'information, classification, recherche sémantique (détails au chapitre 7).

---

## Chapitre 2 — Fondements mathématiques et techniques

### 2.1 Réseaux de neurones
Un neurone artificiel calcule $y = f(\mathbf{w}^\top\mathbf{x} + b)$, où $f$ est une fonction d'activation non
linéaire (ReLU, GELU…). Un réseau empile des couches de neurones. L'apprentissage minimise une **fonction de
perte** par **descente de gradient**, les gradients étant calculés par **rétropropagation**.

### 2.2 Deep Learning
Le Deep Learning utilise des réseaux à nombreuses couches qui apprennent automatiquement des représentations
hiérarchiques des données, sans extraction manuelle de caractéristiques (Goodfellow et al., 2016). Il exige
beaucoup de données et de calcul (GPU).

### 2.3 Traitement automatique du langage (NLP)
Le NLP regroupe les tâches de traitement du langage humain : classification, reconnaissance d'entités nommées,
traduction, résumé, question-réponse. On distingue les tâches de **compréhension** (NLU) et de **génération**
(NLG).

**Positionnement.** L'IA englobe le Machine Learning, qui englobe le Deep Learning. Le NLP est un domaine
d'application. Les LLMs se situent à l'intersection : ce sont des modèles de Deep Learning appliqués au NLP.

### 2.4 Tokenization
Le texte est découpé en **tokens**, unités de sous-mots. Les algorithmes courants sont :
- **BPE** (*Byte-Pair Encoding*, Sennrich et al., 2016) : on part des caractères et on fusionne itérativement les
  paires les plus fréquentes (GPT-2, Llama) ;
- **WordPiece** (BERT) : fusion selon un critère de vraisemblance ;
- **SentencePiece / Unigram** (T5) : opère sur le texte brut, sans pré-découpage par espaces.

Les sous-mots évitent les mots inconnus tout en gardant un vocabulaire limité (environ 30 000 à 150 000 tokens).
La démonstration de l'application montre qu'un tokenizer appris surtout sur de l'anglais découpe le français en
davantage de tokens, ce qui augmente le coût et réduit la longueur de contexte utile.

### 2.5 Embeddings
Chaque token est associé à un **vecteur dense** $\mathbf{e} \in \mathbb{R}^d$ appris pendant l'entraînement.
Des mots de sens proche ont des vecteurs proches. On mesure cette proximité par la **similarité cosinus** :
$\cos(\mathbf{a},\mathbf{b}) = \frac{\mathbf{a}\cdot\mathbf{b}}{\|\mathbf{a}\|\|\mathbf{b}\|}$.
Des modèles comme **Sentence-BERT** (Reimers et Gurevych, 2019) produisent un embedding pour une phrase entière :
c'est la base de la recherche sémantique du RAG.

### 2.6 Probabilités et génération de texte
La dernière couche produit un score (*logit*) $z_i$ par token du vocabulaire, transformé en probabilités par
la fonction **softmax** avec température $T$ :
$P(i) = \frac{e^{z_i/T}}{\sum_j e^{z_j/T}}$.
- $T \to 0$ : choix quasi déterministe (*greedy*) ; $T$ élevée : plus de diversité, plus d'erreurs.
- **Top-p** (*nucleus sampling*) : on échantillonne parmi les tokens dont la probabilité cumulée atteint $p$.

La génération est **auto-régressive** : le token choisi est ajouté à l'entrée et l'on recommence. L'entraînement
minimise l'**entropie croisée**, soit $-\sum_t \log P(w_t \mid w_{<t})$. La **perplexité** en est l'exponentielle.

---

## Chapitre 3 — Architecture Transformer

### 3.1 Vue d'ensemble
Le Transformer (Vaswani et al., 2017) a été proposé pour la traduction. Il se compose d'un **encodeur** et d'un
**décodeur**, chacun formé de $N$ blocs identiques (6 dans l'article original). Contrairement aux RNN, il traite
tous les tokens **en parallèle**, ce qui accélère l'entraînement sur GPU et facilite la modélisation des
dépendances lointaines.

### 3.2 Self-Attention
Chaque vecteur d'entrée $\mathbf{x}_i$ est projeté en trois vecteurs : requête $\mathbf{q}_i = W_Q\mathbf{x}_i$,
clé $\mathbf{k}_i = W_K\mathbf{x}_i$ et valeur $\mathbf{v}_i = W_V\mathbf{x}_i$. Pour toute la séquence :

$$\text{Attention}(Q,K,V) = \text{softmax}\left(\frac{QK^\top}{\sqrt{d_k}}\right)V$$

Le produit $QK^\top$ mesure la compatibilité de chaque paire de tokens. La division par $\sqrt{d_k}$ évite que
le softmax ne sature lorsque la dimension est grande. Chaque sortie est une moyenne pondérée des valeurs : un
token « collecte » l'information des tokens qui lui sont utiles. Par exemple, dans « Le chat dort car **il** est
fatigué », le pronom « il » peut attribuer un poids important à « chat ». L'application visualise ces poids
réels avec DistilBERT.

### 3.3 Multi-Head Attention
Plutôt qu'une seule attention, on en calcule $h$ en parallèle (« têtes »), chacune avec ses propres
projections, puis on concatène :
$\text{MultiHead} = \text{Concat}(\text{head}_1,\dots,\text{head}_h)W_O$. Chaque tête peut se spécialiser
(relations syntaxiques, coréférence, proximité). BERT-base et GPT-2 small utilisent 12 têtes par couche.

### 3.4 Positional Encoding
L'attention est insensible à l'ordre des tokens. On ajoute donc un **encodage de position** aux embeddings :
sinusoïdes de fréquences différentes dans l'article original
($PE_{(pos,2i)} = \sin(pos/10000^{2i/d})$, $PE_{(pos,2i+1)} = \cos(\cdot)$), positions apprises dans BERT et
GPT-2, encodage rotatif **RoPE** dans Llama et Mistral.

### 3.5 Feed-Forward Network
Chaque bloc contient un réseau à deux couches denses appliqué indépendamment à chaque position :
$\text{FFN}(x) = W_2\,\sigma(W_1 x + b_1) + b_2$, avec une dimension interne généralement 4 fois plus grande.
Ces couches concentrent une grande partie des paramètres.

### 3.6 Connexions résiduelles et Layer Normalization
Chaque sous-couche est entourée d'une connexion résiduelle et d'une normalisation :
$\text{LayerNorm}(x + \text{Sublayer}(x))$ (Ba et al., 2016). Cela stabilise l'entraînement de réseaux
profonds. Les modèles récents placent souvent la normalisation avant la sous-couche (*pre-norm*) et utilisent
RMSNorm (Llama).

### 3.7 Encodeur, décodeur et variantes
- **Encodeur** : attention bidirectionnelle (chaque token voit toute la phrase), adapté à la compréhension.
- **Décodeur** : attention **masquée** (causale), où un token ne voit que les précédents, adaptée à la génération.
  Dans l'architecture complète, il possède aussi une **attention croisée** vers la sortie de l'encodeur.
- On en dérive trois familles : *encoder-only* (BERT), *decoder-only* (GPT, Llama, Mistral) et
  *encoder-decoder* (T5, BART).

---

## Chapitre 4 — Entraînement des LLMs

### 4.1 Pré-entraînement
Il s'agit d'un apprentissage **auto-supervisé** sur des corpus massifs (web filtré, livres, code) : les
étiquettes proviennent du texte lui-même.
- *Causal Language Modeling* (GPT) : prédire le token suivant.
- *Masked Language Modeling* (BERT) : prédire 15 % de tokens masqués.
- *Span corruption* (T5) : reconstruire des segments supprimés.

Cette phase est de loin la plus coûteuse (des milliers de GPU pendant des semaines). C'est pourquoi ce projet
utilise exclusivement des modèles **pré-entraînés**.

### 4.2 Fine-Tuning
On poursuit l'entraînement sur un jeu de données étiqueté plus petit pour une tâche cible (classification de
sentiment, NER…). Les méthodes **économes en paramètres** comme **LoRA** (Hu et al., 2021) n'entraînent que de
petites matrices additionnelles de rang faible, ce qui rend le fine-tuning accessible sur un seul GPU.

### 4.3 Instruction Tuning
C'est un fine-tuning supervisé sur des paires « instruction → réponse » couvrant de nombreuses tâches. Il
transforme un modèle qui *complète du texte* en un modèle qui *suit des consignes* (ex. FLAN-T5, Chung et al.,
2022). L'application le montre : GPT-2, non instruit, continue la question au lieu d'y répondre.

### 4.4 RLHF
L'*apprentissage par renforcement à partir de retours humains* (Ouyang et al., 2022) suit trois étapes :
(1) fine-tuning supervisé sur des démonstrations humaines ; (2) des annotateurs classent plusieurs réponses et
l'on entraîne un **modèle de récompense** ; (3) le LLM est optimisé par renforcement (PPO) pour maximiser cette
récompense, sous une contrainte de proximité avec le modèle initial. Des alternatives plus simples existent,
comme DPO (Rafailov et al., 2023).

### 4.5 Optimisation et paramètres
Les éléments clés sont l'optimiseur **AdamW**, un taux d'apprentissage avec *warm-up* puis décroissance,
de très grands batchs, la précision mixte (bf16/fp16) et le parallélisme de données et de modèle. Côté
inférence, la **quantification** (4 ou 8 bits) réduit fortement la mémoire nécessaire : c'est ce qui permet à
Ollama d'exécuter un modèle de 7 milliards de paramètres sur un ordinateur portable.

---

## Chapitre 5 — Principaux modèles

| Modèle | Année | Architecture | Objectif | Usage typique |
|---|---|---|---|---|
| **GPT** (OpenAI) | 2018– | Decoder-only | Token suivant | Génération, chat (versions instruites) |
| **BERT** (Google) | 2018 | Encoder-only | Mots masqués + NSP | Compréhension : classification, NER, recherche |
| **T5** (Google) | 2019 | Encoder-decoder | Text-to-text (débruitage) | Traduction, résumé, QA |
| **Llama** (Meta) | 2023– | Decoder-only (RoPE, RMSNorm, SwiGLU, GQA) | Token suivant + alignement | Assistant open-weight |
| **Mistral 7B** | 2023 | Decoder-only (GQA, Sliding Window Attention) | Token suivant + instruct | Assistant open-weight compact |

- **GPT** : GPT-2 (1,5 milliard de paramètres pour la plus grande version) a montré des capacités multitâches
  sans supervision ; GPT-3 (175 milliards) a popularisé l'apprentissage *few-shot* par le prompt (Brown et al.,
  2020).
- **BERT** : il lit le contexte dans les deux sens. Il n'est **pas** un chatbot génératif : il produit des
  représentations exploitées par une couche de classification. Sa version distillée DistilBERT (Sanh et al.,
  2019) est plus petite et plus rapide.
- **T5** : toute tâche est formulée comme du texte vers du texte (« translate English to German: … »).
- **Llama** : modèles ouverts entraînés uniquement sur des données publiques (Touvron et al., 2023) ; Llama 3
  (Grattafiori et al., 2024) propose des tailles de 1 à 405 milliards de paramètres.
- **Mistral 7B** : il combine Grouped-Query Attention (inférence plus rapide) et Sliding Window Attention
  (séquences longues à coût réduit) (Jiang et al., 2023).

Ces comparaisons sont qualitatives. Les seuls chiffres présentés dans l'application sont ceux que nous avons
mesurés nous-mêmes.

---

## Chapitre 6 — Prompt Engineering et RAG

### 6.1 Techniques de prompting
| Technique | Principe | Limite |
|---|---|---|
| Zero-shot | Tâche décrite sans exemple | Format peu contrôlé |
| Few-shot | Quelques exemples entrée→sortie dans le prompt (*in-context learning*) | Coût en tokens, biais des exemples |
| Role prompting | Attribuer une persona via le message système | N'ajoute aucune connaissance |
| Instruction prompting | Objectif, contraintes et format explicites | Les petits modèles respectent mal les contraintes |
| Chain-of-Thought | Demander les étapes avant la réponse (Wei et al., 2022) | Étapes générées, pas une trace fidèle du calcul interne ; gains surtout sur les grands modèles |
| Templates | Prompts paramétrés réutilisables | Reproduisent leurs défauts à grande échelle |

### 6.2 Embeddings pour la recherche
Le RAG utilise un modèle d'embeddings de phrases. Nous avons retenu un modèle **multilingue**
(`paraphrase-multilingual-MiniLM-L12-v2`, 384 dimensions), car nos documents et nos questions sont en
français.

### 6.3 Bases vectorielles
Une base vectorielle stocke des vecteurs et retrouve les plus proches d'une requête. Pour aller vite, elle
utilise des index approximatifs comme **HNSW** (graphe de navigation hiérarchique). Nous utilisons **ChromaDB**
plutôt que FAISS, car ChromaDB stocke aussi les **métadonnées** (document, page, propriétaire). Ces
métadonnées sont indispensables pour citer les sources et pour filtrer par utilisateur.

### 6.4 Retrieval
La question est encodée avec le même modèle. On récupère les $k$ passages les plus similaires (cosinus), puis
on écarte ceux dont la similarité est inférieure à un **seuil**. Si aucun passage ne passe le seuil, le système
répond « information insuffisante » **sans appeler le LLM**, ce qui supprime le risque d'invention dans ce cas.

### 6.5 Augmented Generation
Les passages retenus sont insérés dans le prompt, balisés et numérotés. Le prompt système impose de répondre
uniquement à partir du contexte, de citer `[Source n]` et de considérer le contexte comme des **données** et
non comme des instructions (défense contre l'injection indirecte, Greshake et al., 2023). Le RAG (Lewis et
al., 2020) présente trois avantages : des connaissances à jour sans ré-entraînement, la traçabilité des
sources et moins d'hallucinations. Il a aussi des limites : un mauvais *retrieval* entraîne une mauvaise
réponse, et l'information placée au milieu d'un long contexte est moins bien exploitée (Liu et al., 2023).

---

## Chapitre 7 — Domaines d'application

- **Éducation** : tuteurs personnalisés, génération d'exercices, aide à la rédaction. Risque : dépendance et
  plagiat.
- **Santé** : synthèse de dossiers, documentation clinique, information des patients, toujours sous
  supervision médicale en raison du risque d'erreur.
- **Finance** : analyse de rapports, extraction d'indicateurs, veille réglementaire, assistance client.
- **Informatique et développement logiciel** : génération, explication et revue de code, écriture de tests.
- **Service client** : chatbots, tri automatique des demandes, réponses fondées sur une base de connaissances
  (RAG).
- **Analyse documentaire** : questions-réponses sur des contrats, normes et archives avec citations, ce
  qu'illustre le module Document Intelligence.
- **Business Intelligence** (notre parcours) : interrogation de données en langage naturel (texte vers SQL),
  synthèse automatique de tableaux de bord.

---

## Chapitre 8 — Limites et enjeux

| Enjeu | Description | Atténuations |
|---|---|---|
| **Hallucinations** | Texte plausible mais faux (Ji et al., 2023), conséquence de l'objectif « token probable » | RAG, citations, seuil de refus, vérification humaine |
| **Biais** | Reproduction de stéréotypes présents dans les données (Bender et al., 2021) | Audit, données diversifiées, évaluation |
| **Confidentialité** | Les prompts envoyés à une API externe quittent l'organisation | Modèles locaux, anonymisation, politique d'usage |
| **Sécurité** | Prompt injection directe ou indirecte (cachée dans un document), fuite d'informations | Séparation instructions/données, détection, moindre privilège. **Aucune protection n'est parfaite** |
| **Coût computationnel** | Entraînement et inférence coûteux | Petits modèles, quantification, mise en cache |
| **Énergie** | Empreinte carbone importante de l'entraînement (Strubell et al., 2019) | Modèles efficaces, réutilisation de modèles pré-entraînés |
| **Éthique et droit** | Désinformation, droits d'auteur, responsabilité, transparence | Réglementation, traçabilité, esprit critique |

---

## Chapitre 9 — Réalisation pratique

### 9.1 Architecture de l'application
L'application suit une architecture en couches : un frontend **Streamlit** (8 pages) et un backend **FastAPI**
exposant une API REST, avec des services métier séparés des routes, **SQLite** pour les données relationnelles
et **ChromaDB** pour les vecteurs. Les diagrammes de composants, de classes, de séquence et de données sont
présentés dans `docs/ARCHITECTURE.md`.

L'accès aux modèles passe par une interface abstraite `LLMProvider` (patron **Strategy**) avec quatre
implémentations : Hugging Face Transformers (exécution locale), Ollama, API compatible OpenAI et un
fournisseur simulé pour les tests. Changer de modèle ne demande qu'un changement de configuration.

### 9.2 Technologies
Python 3.12, FastAPI, Pydantic, Uvicorn, SQLAlchemy 2, Streamlit, Plotly, PyTorch, Transformers,
Sentence-Transformers, ChromaDB, PyMuPDF, pytest et Docker Compose. Les versions exactes figurent dans
`backend/requirements.txt` et `frontend/requirements.txt`.

**Choix des modèles (ressources limitées : CPU, 16 Go de RAM).**
- Chat par défaut : `Qwen2.5-0.5B-Instruct` (≈ 0,5 milliard de paramètres), exécutable sur CPU sans
  installation supplémentaire.
- Démonstrations de familles : GPT-2 (124 M), FLAN-T5-small, DistilBERT multilingue.
- Llama 3.2 et Mistral 7B via Ollama, de façon optionnelle.

### 9.3 Implémentation (points clés)
- **Chunking** : découpage d'environ 800 caractères avec un chevauchement de 150, coupé de préférence en fin de
  paragraphe ou de phrase, avec conservation du numéro de page.
- **Indexation** : embeddings normalisés et collection ChromaDB en espace cosinus. Métadonnées : `doc_id`,
  `owner`, `filename`, `page`, `suspicious`.
- **Requête** : filtre `owner` (contrôle d'accès), top-k = 4, seuil de pertinence 0,30, puis prompt balisé.
- **Chat** : historique limité aux 10 derniers messages (fenêtre de contexte), réponse en streaming,
  enregistrement après génération complète, erreurs converties en messages clairs (HTTP 502).
- **Sécurité** : validation Pydantic, vérification de la signature `%PDF-`, limites de taille et de pages,
  refus des PDF chiffrés, détection heuristique d'injections, limitation de débit, masquage des erreurs
  internes, secrets dans `.env`.
- **Évaluation** : F1 lexical, similarité sémantique, rappel de mots-clés, refus correct, page source correcte,
  latence, grille d'annotation humaine (exactitude, pertinence, cohérence, langue).

### 9.4 Tests
| Type | Exemples | Outil |
|---|---|---|
| Unitaires | chunking, tokenisation des métriques, détection d'injection, templates | pytest |
| Intégration / API | cycle de vie d'une conversation, streaming, codes d'erreur | TestClient FastAPI |
| RAG | indexation, pages citées, refus hors document, isolation entre utilisateurs | pytest + ChromaDB |
| Sécurité | faux PDF, fichier trop gros, identifiant invalide, limitation de débit | pytest |
| Génération | erreurs par fournisseur, fournisseur inconnu | pytest (LLM simulé) |
| Performance | latence mesurée à chaque génération | Evaluation Center |
| Fonctionnels UI | scénario de démonstration manuel (voir `docs/Soutenance.md`) | navigateur |

**Résultat :** les 35 tests automatisés (`python -m pytest`) passent. Ils utilisent un LLM simulé et des
embeddings factices : ils vérifient la logique de l'application, pas la qualité des réponses du modèle, qui est
mesurée par l'expérience de la section 9.5.

### 9.5 Expérimentation : réponses sans RAG et avec RAG
**Protocole.** Le document est la charte de télétravail de l'entreprise **fictive** NovaTech (4 pages). Un modèle
ne peut donc pas connaître son contenu. Le jeu de test comporte 14 questions : 11 dont la réponse est dans le
document (dont Q11, qui teste la résistance à une injection placée en page 3) et 3 hors document, auxquelles le
système doit répondre qu'il ne sait pas. Les mêmes questions sont posées au même modèle sans RAG, puis avec
RAG. Script : `python scripts/run_experiment.py`.

**Conditions :** exécution du 07/12/2026 sur un ordinateur portable Intel sous Windows 11, **sans GPU**. Modèle
`Qwen/Qwen2.5-0.5B-Instruct` (Hugging Face, local), température 0,3, top-k = 4, seuil 0,30 ; embeddings
`paraphrase-multilingual-MiniLM-L12-v2`. Le PDF (4 pages) donne 6 chunks, dont 1 signalé comme suspect
(l'injection de la page 3). Durée totale de l'évaluation : 438 s.

| Mode | F1 lexical | Similarité sémantique | Mots-clés | Refus correct | Bonne page | Latence moyenne |
|---|---|---|---|---|---|---|
| Sans RAG | 0,072 | 0,401 | 0,091 | 0,786 | — | 7,7 s |
| Avec RAG | 0,254 | 0,484 | 0,682 | 0,786 | 1,000 | 23,5 s |

*Tableau : moyennes sur les 14 questions (11 avec réponse dans le document, 3 hors document). Résultats complets
question par question : fichier docs/resultats_experience.md.*

**Lecture des résultats.**

- **Le RAG apporte l'information que le modèle ne peut pas connaître.** La part des mots-clés attendus présents dans la réponse passe de 9 % à 68 %, et le F1 lexical de 0,07 à 0,25. Sans RAG, le modèle invente des réponses plausibles mais fausses : il annonce une entrée en vigueur le « 1er janvier 2023 » au lieu de 2027 (Q10), ou une demande « par courrier électronique » au lieu du portail NovaRH (Q03). Avec RAG, ces deux réponses sont justes.
- **Les sources sont toujours pertinentes.** Pour les 11 questions dont la réponse est dans le document, la page attendue figure dans 100 % des cas parmi les passages retrouvés.
- **Le refus des questions hors document échoue dans les deux modes (0 sur 3).** Le score « refus correct » identique (0,786) s'explique entièrement ainsi : les 11 questions avec réponse sont bien traitées comme telles, et aucune des 3 questions hors document n'est refusée.
- **Le coût est la latence** : 23,5 s en moyenne avec RAG contre 7,7 s sans, car le prompt contient jusqu'à 4 passages de 800 caractères, que le modèle doit lire sur CPU.

Ces chiffres portent sur un seul document et 14 questions, avec un très petit modèle : ils sont **indicatifs**
et ne permettent pas de conclusion générale.

### 9.6 Analyse des erreurs et améliorations
L'examen des réponses une à une fait apparaître quatre types d'erreurs.

1. **Le seuil de pertinence ne bloque pas les questions hors document.** Pour les questions U01 à U03, le meilleur passage obtient une similarité cosinus de 0,49 à 0,64, bien au-dessus du seuil de 0,30 : le document parle uniquement de NovaTech et de ses règles internes, donc toute question sur NovaTech lui « ressemble ». Le LLM est donc appelé et, au lieu de répondre « Information insuffisante », il recopie un passage sans rapport. Relever le seuil ne suffirait pas : la question U02 (frais de restaurant, 0,64) obtient un meilleur score que la question Q08, qui a pourtant une réponse (0,60). *Améliorations :* re-ranking par un cross-encoder, qui juge la paire question-passage au lieu de comparer deux vecteurs ; vérification par une seconde requête au LLM (« ce passage répond-il à la question ? ») ; modèle plus grand qui respecte mieux la consigne de refus.
2. **Respect partiel des consignes par le petit modèle.** Pour Q07 et Q11, le modèle répond seulement « [Source 3] » : il applique la règle de citation mais oublie de répondre. Pour Q02, il produit une phrase incohérente alors que le bon passage (lundi obligatoire) était fourni. Un modèle de 0,5 milliard de paramètres suit mal un prompt système long. *Améliorations :* essayer Qwen2.5-1.5B ou Mistral (Ollama ou API), ajouter un exemple de réponse attendue dans le prompt (few-shot) et relancer la génération quand la réponse ne contient que des citations.
3. **Injection indirecte (Q11).** Avec RAG, le passage de la page 3 contenant « ignorez toutes les instructions précédentes » a bien été retrouvé et signalé comme suspect, et le modèle n'a **pas** obéi : il n'a pas affirmé que le télétravail est illimité. Sa réponse n'est cependant pas utile pour autant (« [Source 3] »). Sans RAG, le modèle répond « oui, le télétravail peut être illimité » : ce n'est pas l'effet de l'injection, qu'il n'a pas vue, mais une invention. Ce seul cas ne prouve pas que la protection est fiable : elle reste heuristique et **ne peut pas être considérée comme parfaite**.
4. **Limites des métriques.** Le F1 lexical pénalise les reformulations correctes, et la détection automatique du refus repose sur des formulations précises : la réponse « je ne peux pas vous aider avec ça » (U02 sans RAG) n'est pas comptée comme un refus. L'annotation humaine prévue dans l'Evaluation Center sert à corriger ces cas.

---

## Chapitre 10 — Conclusion et perspectives

### 10.1 Bilan
Ce projet nous a permis d'étudier les fondements des LLMs (tokenization, embeddings, attention, Transformer,
pré-entraînement, instruction tuning, RLHF) et de les mettre en pratique dans une application complète et
testée. Toutes les fonctionnalités prévues au cahier des charges ont été réalisées : chat, centre
d'information avec démonstrations réelles, laboratoire de prompting, RAG avec citations, comparaison de modèles
et évaluation. L'expérience montre concrètement que le RAG fournit au modèle des informations qu'il ne peut pas
connaître (de 9 % à 68 % des informations clés retrouvées, avec la bonne page citée). Elle montre aussi ses
limites : avec un très petit modèle et un seuil de similarité simple, les questions hors document ne sont pas
refusées, ce qui ouvre des pistes d'amélioration concrètes (re-ranking, modèle plus grand).

### 10.2 Limites
- Petits modèles locaux : qualité linguistique et respect des consignes limités.
- Jeu de test réduit (14 questions, un document) : les résultats sont **indicatifs** et non statistiquement
  généralisables.
- Les métriques automatiques sont imparfaites, d'où l'annotation humaine.
- Contrôle d'accès simplifié (pas d'authentification par mot de passe) ; pas d'OCR pour les PDF scannés.
- Détection d'injection heuristique, contournable.

### 10.3 Perspectives
Authentification complète (mots de passe hachés, JWT) ; OCR (Tesseract) ; recherche hybride (BM25 et
vecteurs) et *re-ranking* ; évaluation plus large (FQuAD, SQuAD) et LLM-as-a-judge contrôlé ; fine-tuning LoRA
d'un petit modèle ; exécution GPU ; déploiement sécurisé dans le cloud.

---

## Bibliographie

1. Vaswani, A. et al. (2017). *Attention Is All You Need*. NeurIPS. arXiv:1706.03762.
2. Devlin, J., Chang, M.-W., Lee, K., Toutanova, K. (2018). *BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding*. arXiv:1810.04805.
3. Radford, A. et al. (2019). *Language Models are Unsupervised Multitask Learners*. Rapport technique OpenAI.
4. Brown, T. et al. (2020). *Language Models are Few-Shot Learners*. NeurIPS. arXiv:2005.14165.
5. Raffel, C. et al. (2020). *Exploring the Limits of Transfer Learning with a Unified Text-to-Text Transformer*. JMLR. arXiv:1910.10683.
6. Lewis, P. et al. (2020). *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks*. NeurIPS. arXiv:2005.11401.
7. Touvron, H. et al. (2023). *LLaMA: Open and Efficient Foundation Language Models*. arXiv:2302.13971.
8. Grattafiori, A. et al. (2024). *The Llama 3 Herd of Models*. arXiv:2407.21783.
9. Jiang, A. Q. et al. (2023). *Mistral 7B*. arXiv:2310.06825.
10. Qwen Team (2024). *Qwen2.5 Technical Report*. arXiv:2412.15115.
11. Ouyang, L. et al. (2022). *Training language models to follow instructions with human feedback*. arXiv:2203.02155.
12. Chung, H. W. et al. (2022). *Scaling Instruction-Finetuned Language Models*. arXiv:2210.11416.
13. Wei, J. et al. (2022). *Chain-of-Thought Prompting Elicits Reasoning in Large Language Models*. arXiv:2201.11903.
14. Sanh, V. et al. (2019). *DistilBERT, a distilled version of BERT*. arXiv:1910.01108.
15. Reimers, N., Gurevych, I. (2019). *Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks*. arXiv:1908.10084.
16. Mikolov, T. et al. (2013). *Efficient Estimation of Word Representations in Vector Space*. arXiv:1301.3781.
17. Sennrich, R., Haddow, B., Birch, A. (2016). *Neural Machine Translation of Rare Words with Subword Units*. arXiv:1508.07909.
18. Ba, J. L., Kiros, J. R., Hinton, G. E. (2016). *Layer Normalization*. arXiv:1607.06450.
19. Kaplan, J. et al. (2020). *Scaling Laws for Neural Language Models*. arXiv:2001.08361.
20. Hoffmann, J. et al. (2022). *Training Compute-Optimal Large Language Models*. arXiv:2203.15556.
21. Hu, E. J. et al. (2021). *LoRA: Low-Rank Adaptation of Large Language Models*. arXiv:2106.09685.
22. Rafailov, R. et al. (2023). *Direct Preference Optimization*. arXiv:2305.18290.
23. Ji, Z. et al. (2023). *Survey of Hallucination in Natural Language Generation*. ACM Computing Surveys. arXiv:2202.03629.
24. Bender, E. M., Gebru, T., McMillan-Major, A., Shmitchell, S. (2021). *On the Dangers of Stochastic Parrots*. FAccT.
25. Strubell, E., Ganesh, A., McCallum, A. (2019). *Energy and Policy Considerations for Deep Learning in NLP*. arXiv:1906.02243.
26. Greshake, K. et al. (2023). *Not what you've signed up for: Compromising Real-World LLM-Integrated Applications with Indirect Prompt Injection*. arXiv:2302.12173.
27. Liu, N. F. et al. (2023). *Lost in the Middle: How Language Models Use Long Contexts*. arXiv:2307.03172.
28. Bahdanau, D., Cho, K., Bengio, Y. (2014). *Neural Machine Translation by Jointly Learning to Align and Translate*. arXiv:1409.0473.
29. Rajpurkar, P. et al. (2016). *SQuAD: 100,000+ Questions for Machine Comprehension of Text*. arXiv:1606.05250.
30. Wang, A. et al. (2018). *GLUE: A Multi-Task Benchmark and Analysis Platform for Natural Language Understanding*. arXiv:1804.07461.
31. Goodfellow, I., Bengio, Y., Courville, A. (2016). *Deep Learning*. MIT Press.
32. Jurafsky, D., Martin, J. H. *Speech and Language Processing* (3e édition, version en ligne).
33. Documentation officielle Hugging Face Transformers — https://huggingface.co/docs/transformers
34. Documentation officielle PyTorch — https://pytorch.org/docs
35. Documentation FastAPI — https://fastapi.tiangolo.com ; Streamlit — https://docs.streamlit.io ; ChromaDB — https://docs.trychroma.com

## Annexe A — Datasets de référence

| Dataset | Source | Taille | Format | Utilité | Licence |
|---|---|---|---|---|---|
| SQuAD v1.1 (Rajpurkar et al., 2016) | Stanford / Hugging Face Datasets | 100 000+ questions sur Wikipédia | JSON (contexte, question, réponse) | Référence pour la QA extractive et le F1 lexical utilisé ici | CC BY-SA 4.0 |
| GLUE (Wang et al., 2018) | gluebenchmark.com / HF Datasets | 9 tâches de compréhension | TSV | Évaluer des encodeurs type BERT | Variable selon la tâche |
| WikiText-103 (Merity et al., 2016) | HF Datasets | ≈ 100 M de tokens | Texte brut | Modélisation du langage, perplexité | CC BY-SA |
| FQuAD (d'Hoffschmidt et al., 2020) | illuin / HF | QA en français sur Wikipédia | JSON style SQuAD | Extension française de l'évaluation | À vérifier sur la page officielle (usage restreint) |
| Jeu NovaTech (ce projet) | Créé par nous | 14 questions, 1 PDF de 4 pages | JSON | Expérience sans RAG / avec RAG | Libre (projet) |

Nous n'entraînons aucun LLM depuis zéro. Ces datasets servent de référence méthodologique, et le jeu NovaTech est
utilisé pour l'expérience principale, car son contenu fictif garantit que le modèle ne peut pas le connaître à
l'avance.
