# Architecture de LLM Studio

## 1. Vue en couches

| Couche | Composants | Responsabilité |
|---|---|---|
| Présentation | Streamlit (`frontend/`) | 8 pages, saisie, affichage, graphiques. Aucune logique IA. |
| API | FastAPI (`backend/app/api/`) | Routes HTTP, validation Pydantic, codes d'erreur, rate limiting |
| Services | `backend/app/services/` | Logique métier : LLM, RAG, embeddings, prompts, évaluation |
| Accès aux données | SQLAlchemy (SQLite), ChromaDB | Persistance relationnelle et vectorielle |
| Modèles | Transformers (local), Ollama, API compatible OpenAI | Inférence |

Le frontend ne parle **qu'à l'API** : on pourrait le remplacer par React sans toucher au backend.

## 2. Diagramme de composants

```mermaid
flowchart TB
  subgraph Frontend [Frontend Streamlit]
    P1[Dashboard] & P2[AI Chat] & P3[Info Center] & P4[Prompt Lab]
    P5[Document Intelligence] & P6[Model Comparison] & P7[Evaluation] & P8[Settings]
    C[components/api.py]
  end
  subgraph Backend [Backend FastAPI]
    R1[api/chat.py] & R2[api/documents.py] & R3[api/lab.py] & R4[api/system.py]
    S1[LLMService] & S2[RAGService] & S3[EmbeddingService] & S4[EvaluationService] & S5[PromptService] & S6[PedagogyService]
    SEC[core/security.py]
  end
  P1 & P2 & P3 & P4 & P5 & P6 & P7 & P8 --> C --> R1 & R2 & R3 & R4
  R1 --> S1
  R2 --> S2 --> S3 & S1
  R3 --> S5 & S1 & S6
  R4 --> S4 --> S2
  R2 --> SEC
  S1 --> HF[Transformers local] & OL[Ollama :11434] & OA[API OpenAI-compatible]
  S2 --> CH[(ChromaDB)]
  R1 & R2 & R4 --> DB[(SQLite)]
```

## 3. Patron Strategy pour les fournisseurs LLM

```mermaid
classDiagram
  class LLMProvider {
    <<abstract>>
    +generate(messages, model, params) str
    +stream(messages, model, params) Iterator
    +list_models() list
    +is_available() bool
  }
  LLMProvider <|-- HuggingFaceProvider
  LLMProvider <|-- OllamaProvider
  LLMProvider <|-- OpenAICompatibleProvider
  LLMProvider <|-- MockProvider
  class LLMService {
    +providers: dict
    +runtime: RuntimeConfig
    +chat(messages, provider, model) dict
    +stream(...)
    +update_runtime(...)
  }
  LLMService o-- LLMProvider
```

Ajouter un fournisseur = écrire une classe de ~40 lignes et l'enregistrer dans `LLMService.providers`.

## 4. Séquence d'une question RAG

```mermaid
sequenceDiagram
  actor U as Utilisateur
  participant FE as Streamlit
  participant API as FastAPI
  participant RAG as RAGService
  participant E as Embeddings
  participant V as ChromaDB
  participant L as LLM
  U->>FE: question
  FE->>API: POST /api/rag/query (X-User-Id)
  API->>RAG: answer(question, owner)
  RAG->>E: embed(question)
  RAG->>V: query(vecteur, top_k, where owner=…)
  V-->>RAG: passages + pages + distances
  RAG->>RAG: filtre seuil de pertinence
  alt aucun passage pertinent
    RAG-->>API: "Information insuffisante" (LLM non appelé)
  else passages trouvés
    RAG->>L: prompt système + CONTEXTE balisé + QUESTION
    L-->>RAG: réponse avec [Source n]
  end
  RAG-->>API: réponse + sources (fichier, page, score)
  API-->>FE: JSON
  FE-->>U: réponse + cartes de sources
```

## 5. Modèle de données (SQLite)

```mermaid
erDiagram
  CONVERSATION ||--o{ MESSAGE : contient
  CONVERSATION { int id string owner string title datetime created_at datetime updated_at }
  MESSAGE { int id int conversation_id string role text content string provider string model float latency_ms }
  DOCUMENT { string id string owner string filename int pages int chunks int size_bytes int injection_flags }
  EVALUATION_RUN { int id string owner string dataset string provider string model text results_json text summary_json text annotations_json }
```

Les chunks et leurs vecteurs sont dans ChromaDB, avec les métadonnées `doc_id`, `owner`, `filename`,
`page`, `chunk_index`, `suspicious`.

## 6. Points d'entrée de l'API

| Méthode | Route | Module |
|---|---|---|
| GET | `/api/health`, `/api/stats` | Dashboard |
| GET/PUT | `/api/settings` | Settings |
| GET/POST | `/api/conversations` | Chat |
| DELETE | `/api/conversations/{id}` | Chat |
| GET/POST | `/api/conversations/{id}/messages` (+ `/stream`) | Chat |
| POST/GET/DELETE | `/api/documents` | RAG |
| POST | `/api/rag/query` | RAG |
| GET/POST | `/api/prompts/techniques`, `/run`, `/compare` | Prompt Lab |
| GET/POST | `/api/models/catalog`, `/compare`, `/tokenize`, `/fill-mask`, `/attention` | Comparaison / Info |
| GET/POST/PUT | `/api/evaluation/datasets`, `/run`, `/runs`, `/runs/{id}/annotations` | Évaluation |

Documentation interactive : http://localhost:8000/docs
