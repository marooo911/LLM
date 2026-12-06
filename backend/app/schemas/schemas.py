"""Schémas Pydantic : contrat d'entrée/sortie de l'API (validation automatique)."""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class ConversationOut(BaseModel):
    id: int
    title: str
    created_at: datetime
    updated_at: datetime


class MessageOut(BaseModel):
    id: int
    role: str
    content: str
    provider: str | None = None
    model: str | None = None
    latency_ms: float | None = None
    created_at: datetime


class ChatRequest(BaseModel):
    content: str = Field(..., min_length=1, max_length=8000)
    provider: str | None = None
    model: str | None = None


class SettingsUpdate(BaseModel):
    provider: str | None = None
    model: str | None = Field(None, max_length=120)
    temperature: float | None = Field(None, ge=0.0, le=2.0)
    max_tokens: int | None = Field(None, ge=16, le=4096)
    top_k: int | None = Field(None, ge=1, le=10)
    min_relevance: float | None = Field(None, ge=0.0, le=1.0)


class DocumentOut(BaseModel):
    id: str
    filename: str
    pages: int
    chunks: int
    size_bytes: int
    injection_flags: int
    created_at: datetime


class RAGQuery(BaseModel):
    question: str = Field(..., min_length=1, max_length=2000)
    doc_ids: list[str] | None = None
    use_rag: bool = True
    provider: str | None = None
    model: str | None = None


class PromptRun(BaseModel):
    technique: str
    task: str = Field(..., min_length=1, max_length=2000)
    input: str = Field("", max_length=4000)
    few_shot_examples: str = Field("", max_length=4000)
    role: str = Field("", max_length=500)
    template: str = Field("", max_length=4000)
    variables: dict[str, str] = {}
    provider: str | None = None
    model: str | None = None
    temperature: float | None = Field(None, ge=0.0, le=2.0)


class PromptCompare(BaseModel):
    techniques: list[str] = Field(..., min_length=1, max_length=6)
    task: str = Field(..., min_length=1, max_length=2000)
    input: str = Field("", max_length=4000)
    few_shot_examples: str = Field("", max_length=4000)
    role: str = Field("", max_length=500)
    provider: str | None = None
    model: str | None = None
    temperature: float | None = Field(None, ge=0.0, le=2.0)


class ModelTarget(BaseModel):
    provider: str
    model: str


class ModelCompare(BaseModel):
    question: str = Field(..., min_length=1, max_length=2000)
    targets: list[ModelTarget] = Field(..., min_length=1, max_length=6)
    max_tokens: int | None = Field(256, ge=16, le=2048)


class TextIn(BaseModel):
    text: str = Field(..., min_length=1, max_length=1000)
    model: str | None = None


class EvaluationRequest(BaseModel):
    dataset: str = Field(..., pattern=r"^[A-Za-z0-9_-]+$")
    modes: list[str] = Field(default_factory=lambda: ["no_rag", "rag"])
    doc_ids: list[str] | None = None
    provider: str | None = None
    model: str | None = None


class Annotation(BaseModel):
    key: str  # "<id>|<mode>"
    exactitude: int = Field(..., ge=1, le=5)
    pertinence: int = Field(..., ge=1, le=5)
    coherence: int = Field(..., ge=1, le=5)
    langue: int = Field(..., ge=1, le=5)
    commentaire: str = Field("", max_length=500)


class AnnotationsIn(BaseModel):
    annotations: list[Annotation]
