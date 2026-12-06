"""Configuration centralisée de LLM Studio.

Les valeurs sont lues dans cet ordre de priorité :
1. variables d'environnement ;
2. fichier `.env` à la racine du projet ;
3. valeurs par défaut ci-dessous.

Aucune clé API n'est écrite dans le code : elles viennent uniquement de `.env`.
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

# LLM-Studio/backend/app/core/config.py -> parents[3] = LLM-Studio/
ROOT_DIR = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=ROOT_DIR / ".env", env_file_encoding="utf-8", extra="ignore"
    )

    app_name: str = "LLM Studio"

    # --- Fournisseur LLM par défaut -------------------------------------
    # ollama | openai (toute API compatible OpenAI) | huggingface | mock
    llm_provider: str = "huggingface"
    llm_model: str = "Qwen/Qwen2.5-0.5B-Instruct"

    ollama_base_url: str = "http://127.0.0.1:11434"
    openai_base_url: str = "https://api.mistral.ai/v1"
    openai_api_key: str = ""
    openai_models: str = "mistral-small-latest"  # liste séparée par des virgules
    hf_models: str = "Qwen/Qwen2.5-0.5B-Instruct,openai-community/gpt2,google/flan-t5-small"

    temperature: float = Field(0.3, ge=0.0, le=2.0)
    max_tokens: int = Field(512, ge=16, le=4096)
    request_timeout: float = 180.0

    # --- RAG -------------------------------------------------------------
    embedding_model: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    chunk_size: int = 800
    chunk_overlap: int = 150
    top_k: int = 4
    min_relevance: float = 0.30  # similarité cosinus minimale pour garder un passage

    # --- Modèles pédagogiques (Information Center / Comparaison) --------
    bert_model: str = "distilbert/distilbert-base-multilingual-cased"

    # --- Sécurité et limites --------------------------------------------
    max_pdf_mb: int = 20
    max_pdf_pages: int = 300
    max_prompt_chars: int = 4000
    rate_limit_per_minute: int = 60

    # --- Stockage --------------------------------------------------------
    data_dir: Path = ROOT_DIR / "data"

    @property
    def database_url(self) -> str:
        return f"sqlite:///{(self.data_dir / 'llm_studio.db').as_posix()}"

    @property
    def chroma_dir(self) -> Path:
        return self.data_dir / "vectorstore"

    @property
    def documents_dir(self) -> Path:
        return self.data_dir / "documents"

    @property
    def evaluation_dir(self) -> Path:
        return self.data_dir / "evaluation"

    @property
    def runtime_settings_file(self) -> Path:
        return self.data_dir / "runtime_settings.json"

    def ensure_dirs(self) -> None:
        for d in (self.data_dir, self.chroma_dir, self.documents_dir, self.evaluation_dir):
            d.mkdir(parents=True, exist_ok=True)


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    settings.ensure_dirs()
    return settings
