# 🧠 LLM Studio – Intelligent AI Assistant

> Plateforme pédagogique d'expérimentation des **Large Language Models** : chat, Prompt Engineering,
> RAG sur documents PDF, comparaison de modèles et évaluation.
>
> Projet du module **Machine Learning** — L3 Informatique de Gestion (BI), **ISAAS, Université de Sfax**, 2026/2027.

---

## 1. Présentation

LLM Studio répond à la problématique suivante : *comment fonctionnent les LLMs, et dans quelle mesure le
Prompt Engineering et le RAG améliorent-ils la fiabilité de leurs réponses avec des ressources matérielles
limitées ?*

| Module | Rôle |
|---|---|
| 📊 **Dashboard** | Statistiques d'usage, état des fournisseurs, dernière évaluation |
| 💬 **AI Chat** | Conversation avec historique (SQLite), streaming, Markdown, gestion d'erreurs |
| 📚 **Information Center** | Théorie illustrée + démonstrations **réelles** : tokenization, matrices d'attention |
| 🧪 **Prompt Lab** | Zero-shot, few-shot, rôle, instruction, Chain-of-Thought, templates — comparaison côte à côte |
| 📄 **Document Intelligence** | RAG : PDF → chunks → embeddings → ChromaDB → réponse **avec pages citées** |
| ⚖️ **Model Comparison** | GPT-2, BERT, T5, Llama, Mistral, Qwen : architectures + tests réels sur la même question |
| 📈 **Evaluation Center** | Jeu de test, métriques automatiques, graphiques, annotation humaine, export CSV |
| ⚙️ **Settings** | Fournisseur, modèle, température, top-k, seuil de pertinence |

## 2. Technologies

| Couche | Choix | Pourquoi |
|---|---|---|
| Backend | **FastAPI**, Pydantic, Uvicorn | Validation automatique, Swagger (`/docs`), streaming |
| Frontend | **Streamlit** (multipage) | 100 % Python, thèmes clair/sombre, graphiques |
| LLM | **Hugging Face Transformers** + PyTorch, **Ollama**, API **compatible OpenAI** | Local par défaut, extensible |
| Embeddings | **Sentence-Transformers** `paraphrase-multilingual-MiniLM-L12-v2` | Multilingue → adapté au français |
| Base vectorielle | **ChromaDB** (persistante, similarité cosinus) | Métadonnées (page, propriétaire) → citations + contrôle d'accès |
| PDF | **PyMuPDF** | Extraction rapide page par page |
| Données | **SQLite** + SQLAlchemy 2 | Conversations, documents, évaluations |
| Tests | **pytest** + TestClient | 35 tests, LLM simulé, hors ligne |
| Déploiement | **Docker Compose** | Reproductibilité |

LangChain n'est **pas** utilisé : le pipeline RAG est écrit à la main pour que chaque étape soit explicable.

## 3. Architecture

```
LLM-Studio/
├── backend/app/
│   ├── main.py                 # FastAPI : routes, limitation de débit, gestion d'erreurs
│   ├── api/                    # Routes HTTP (chat, documents/RAG, lab, system/évaluation)
│   ├── core/config.py          # Configuration (.env)
│   ├── core/security.py        # Validation, PDF, détection d'injection, rate limiter
│   ├── database/db.py          # Modèles SQLAlchemy (SQLite)
│   ├── schemas/schemas.py      # Contrats Pydantic
│   └── services/
│       ├── llm_service.py      # Abstraction des fournisseurs (Strategy) : HF, Ollama, OpenAI-compatible, mock
│       ├── embedding_service.py
│       ├── rag_service.py      # Extraction, chunking, ChromaDB, retrieval, génération augmentée
│       ├── prompt_service.py   # Techniques de prompting
│       ├── model_service.py    # Catalogue + tokenization / fill-mask / attention
│       └── evaluation_service.py
├── frontend/  app.py, pages/ (8 pages), components/ (client API, UI)
├── data/      evaluation/ (jeux de test), samples/ (PDF de démo)
├── scripts/   generate_sample_pdf.py, run_experiment.py
├── tests/     tests unitaires et d'intégration
└── docs/      rapport, architecture, soutenance
```

```mermaid
flowchart LR
  U[Utilisateur] --> FE[Streamlit<br/>8 pages]
  FE -- HTTP/JSON + streaming --> API[FastAPI]
  API --> LLM[LLMService]
  API --> RAG[RAGService]
  API --> EV[EvaluationService]
  RAG --> EMB[Sentence-Transformers]
  RAG --> VDB[(ChromaDB)]
  RAG --> LLM
  EV --> RAG
  LLM --> HF[Transformers local]
  LLM --> OL[Ollama]
  LLM --> OA[API compatible OpenAI]
  API --> DB[(SQLite)]
```

Détails : [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## 4. Prérequis

- Windows 10/11, Linux ou macOS ; **Python 3.11 ou 3.12** ; 8 Go de RAM minimum (16 Go conseillés).
- ~3 Go d'espace disque pour les dépendances et les petits modèles (téléchargés au premier usage).
- Optionnel : [Ollama](https://ollama.com) pour Llama et Mistral ; Docker Desktop.

## 5. Installation

```powershell
cd LLM-Studio
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r backend/requirements.txt -r frontend/requirements.txt
copy .env.example .env
python scripts/generate_sample_pdf.py
```

Optionnel (Llama / Mistral en local) :

```powershell
ollama pull llama3.2:1b
ollama pull mistral
```

## 6. Configuration

Tout se règle dans `.env` (voir `.env.example`) ou dans la page **Settings**.
Les clés API ne sont **jamais** écrites dans le code ; `.env` est exclu de Git.

| Variable | Exemple | Rôle |
|---|---|---|
| `LLM_PROVIDER` | `huggingface` / `ollama` / `openai` | Fournisseur par défaut |
| `LLM_MODEL` | `Qwen/Qwen2.5-0.5B-Instruct`, `llama3.2:1b` | Modèle par défaut |
| `OPENAI_BASE_URL`, `OPENAI_API_KEY`, `OPENAI_MODELS` | `https://api.mistral.ai/v1` | API externe compatible OpenAI |
| `EMBEDDING_MODEL` | multilingual MiniLM | Modèle d'embeddings du RAG |
| `CHUNK_SIZE`, `CHUNK_OVERLAP`, `TOP_K`, `MIN_RELEVANCE` | 800, 150, 4, 0.30 | Paramètres RAG |

## 7. Exécution

Deux terminaux :

```powershell
cd backend; ..\.venv\Scripts\uvicorn app.main:app --port 8000
```

```powershell
cd frontend; ..\.venv\Scripts\streamlit run app.py
```

Ou en un clic, pour une démonstration (démarre les deux serveurs, préchauffe tous les modèles hors ligne,
puis ouvre le navigateur) :

```powershell
powershell -ExecutionPolicy Bypass -File .\lancer_demo.ps1
```

- Interface : http://localhost:8501
- API + Swagger : http://localhost:8000/docs

Avec Docker (testé avec Docker 29.8 sous Windows) :

```powershell
docker compose build      # première fois : long (~3,3 Go, PyTorch CPU inclus)
docker compose up         # backend + frontend, puis http://localhost:8501
docker compose down       # arrêt
```

Fermer d'abord l'application lancée en Python : les ports 8000 et 8501 doivent être libres. Les modèles
Hugging Face sont téléchargés dans le volume `app_data` au premier usage. Ollama est optionnel
(`docker compose --profile ollama up`) : son image et ses modèles représentent plusieurs Go à télécharger.

## 8. Tests

```powershell
.\.venv\Scripts\python -m pytest
```

Les tests utilisent un **LLM simulé** et des **embeddings factices** : rapides, déterministes, sans Internet.
Ils couvrent : chunking, sécurité (PDF falsifié, taille, injection, identifiants), prompts, métriques,
API chat (cycle de vie, streaming, isolation entre utilisateurs), RAG (indexation, citations, contrôle
d'accès, refus), comparaison, paramètres, évaluation, limitation de débit.

Expérience avec/sans RAG sur le vrai modèle :

```powershell
.\.venv\Scripts\python scripts/run_experiment.py
```

## 9. Sécurité

- Validation Pydantic + longueur maximale des prompts ; suppression des caractères de contrôle.
- PDF : extension **et** signature `%PDF-`, taille ≤ 20 Mo, ≤ 300 pages, refus des PDF chiffrés.
- Prompt injection : séparation stricte instructions / données dans le prompt RAG, détection heuristique des
  passages suspects (signalés au modèle et à l'utilisateur). **Cette protection n'est pas parfaite.**
- Contrôle d'accès : documents et conversations filtrés par utilisateur (`X-User-Id`).
- Limitation de débit (60 requêtes POST/min par utilisateur), erreurs internes masquées au client.
- Confidentialité : en mode local (Hugging Face / Ollama), aucune donnée ne quitte la machine.

## 10. Dépannage

| Problème | Solution |
|---|---|
| « Backend injoignable » | Lancer `uvicorn` dans `backend/` (port 8000) |
| Premier message très lent | Téléchargement + chargement du modèle (une seule fois) |
| « Ollama n'est pas joignable » | Lancer l'application Ollama ou choisir `huggingface` dans Settings |
| Réponse RAG « Information insuffisante » à tort | Baisser `MIN_RELEVANCE` ou augmenter `TOP_K` dans Settings |
| PDF refusé « aucun texte extractible » | PDF scanné : l'OCR est hors périmètre |
| Erreur 429 | Limite de débit atteinte : patienter une minute |
| `DLL load failed … Nom de fichier ou extension trop long` | Chemin Windows trop long : placer le projet (ou le `.venv`) dans un chemin court, ex. `C:\Projets\LLM-Studio` |
| Téléchargement des modèles bloqué | Définir `HF_HUB_DISABLE_XET=1` avant de lancer le backend |

## 11. Équipe

Projet réalisé en binôme — module Machine Learning, ISAAS 2026/2027.
