"""Module 1 : AI Chat Assistant."""
from __future__ import annotations

import time

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import current_user
from app.core.config import get_settings
from app.core.security import ValidationError, clean_text
from app.database.db import Conversation, Message, SessionLocal, get_db, utcnow
from app.schemas.schemas import ChatRequest, ConversationOut, MessageOut
from app.services.llm_service import LLMError, get_llm_service

router = APIRouter(prefix="/api/conversations", tags=["chat"])

SYSTEM_PROMPT = ("Tu es LLM Studio, un assistant pédagogique spécialisé en intelligence artificielle. "
                 "Réponds en français, de manière claire et structurée (Markdown autorisé). "
                 "Si tu n'es pas sûr d'une information, dis-le.")
HISTORY_LIMIT = 10  # nombre de messages précédents envoyés au modèle (fenêtre de contexte)


def _get_conv(db: Session, conv_id: int, owner: str) -> Conversation:
    conv = db.get(Conversation, conv_id)
    if conv is None or conv.owner != owner:  # pas d'accès aux conversations des autres
        raise HTTPException(404, "Conversation introuvable.")
    return conv


def _build_messages(conv: Conversation, new_content: str) -> list[dict]:
    history = [{"role": m.role, "content": m.content} for m in conv.messages[-HISTORY_LIMIT:]]
    return [{"role": "system", "content": SYSTEM_PROMPT}, *history, {"role": "user", "content": new_content}]


@router.get("", response_model=list[ConversationOut])
def list_conversations(user: str = Depends(current_user), db: Session = Depends(get_db)):
    q = select(Conversation).where(Conversation.owner == user).order_by(Conversation.updated_at.desc())
    return db.scalars(q).all()


@router.post("", response_model=ConversationOut, status_code=201)
def create_conversation(user: str = Depends(current_user), db: Session = Depends(get_db)):
    conv = Conversation(owner=user)
    db.add(conv)
    db.commit()
    return conv


@router.delete("/{conv_id}", status_code=204)
def delete_conversation(conv_id: int, user: str = Depends(current_user), db: Session = Depends(get_db)):
    db.delete(_get_conv(db, conv_id, user))
    db.commit()


@router.get("/{conv_id}/messages", response_model=list[MessageOut])
def list_messages(conv_id: int, user: str = Depends(current_user), db: Session = Depends(get_db)):
    return _get_conv(db, conv_id, user).messages


def _prepare(conv_id: int, req: ChatRequest, user: str, db: Session) -> tuple[Conversation, str]:
    conv = _get_conv(db, conv_id, user)
    try:
        content = clean_text(req.content, get_settings().max_prompt_chars)
    except ValidationError as exc:
        raise HTTPException(400, str(exc)) from exc
    return conv, content


def _save_exchange(db: Session, conv: Conversation, question: str, answer: str,
                   provider: str, model: str, latency: float) -> Message:
    db.add(Message(conversation_id=conv.id, role="user", content=question))
    msg = Message(conversation_id=conv.id, role="assistant", content=answer,
                  provider=provider, model=model, latency_ms=latency)
    db.add(msg)
    if conv.title == "Nouvelle conversation":
        conv.title = question[:60] + ("…" if len(question) > 60 else "")
    conv.updated_at = utcnow()
    db.commit()
    return msg


@router.post("/{conv_id}/messages", response_model=MessageOut)
def send_message(conv_id: int, req: ChatRequest, user: str = Depends(current_user),
                 db: Session = Depends(get_db)):
    conv, content = _prepare(conv_id, req, user, db)
    try:
        result = get_llm_service().chat(_build_messages(conv, content), req.provider, req.model)
    except LLMError as exc:
        # Erreur de génération : on n'enregistre rien et on renvoie un message clair.
        raise HTTPException(502, str(exc)) from exc
    return _save_exchange(db, conv, content, result["content"], result["provider"],
                          result["model"], result["latency_ms"])


@router.post("/{conv_id}/messages/stream")
def stream_message(conv_id: int, req: ChatRequest, user: str = Depends(current_user),
                   db: Session = Depends(get_db)):
    conv, content = _prepare(conv_id, req, user, db)
    messages = _build_messages(conv, content)
    try:
        iterator, provider, model = get_llm_service().stream(messages, req.provider, req.model)
    except LLMError as exc:
        raise HTTPException(502, str(exc)) from exc

    def generate():
        parts: list[str] = []
        start = time.perf_counter()
        try:
            for piece in iterator:
                parts.append(piece)
                yield piece
        except LLMError as exc:
            yield f"\n\n⚠️ **Erreur de génération** : {exc}"
            return
        answer = "".join(parts).strip()
        if answer:
            with SessionLocal() as s:  # nouvelle session : la requête initiale est terminée
                c = s.get(Conversation, conv.id)
                _save_exchange(s, c, content, answer, provider, model,
                               round((time.perf_counter() - start) * 1000, 1))

    return StreamingResponse(generate(), media_type="text/plain; charset=utf-8")
