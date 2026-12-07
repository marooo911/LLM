"""Module 4 : Document Intelligence (RAG)."""
from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from starlette.concurrency import run_in_threadpool
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import current_user
from app.core.config import get_settings
from app.core.security import ValidationError, clean_text, safe_filename, validate_pdf
from app.database.db import Document, get_db
from app.schemas.schemas import DocumentOut, RAGQuery
from app.services.llm_service import LLMError
from app.services.rag_service import get_rag_service

router = APIRouter(prefix="/api", tags=["rag"])


@router.post("/documents", response_model=DocumentOut, status_code=201)
async def upload_document(file: UploadFile = File(...), user: str = Depends(current_user),
                          db: Session = Depends(get_db)):
    settings = get_settings()
    # Lecture bornée : on ne charge pas plus que la limite + 1 octet.
    content = await file.read(settings.max_pdf_mb * 1024 * 1024 + 1)
    filename = safe_filename(file.filename or "document.pdf")
    try:
        await run_in_threadpool(validate_pdf, filename, content, settings.max_pdf_mb, settings.max_pdf_pages)
    except ValidationError as exc:
        raise HTTPException(400, str(exc)) from exc
    doc_id = str(uuid.uuid4())
    try:
        # Indexation (et éventuel téléchargement du modèle d'embeddings) exécutée dans un
        # thread : sinon elle bloquerait la boucle asynchrone et tout le serveur.
        info = await run_in_threadpool(lambda: get_rag_service().index_document(doc_id, user, filename, content))
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    # Copie locale du PDF (dossier par utilisateur), utile pour la traçabilité.
    user_dir = settings.documents_dir / user
    user_dir.mkdir(parents=True, exist_ok=True)
    (user_dir / f"{doc_id}.pdf").write_bytes(content)
    doc = Document(id=doc_id, owner=user, filename=filename, pages=info["pages"], chunks=info["chunks"],
                   size_bytes=len(content), injection_flags=info["injection_flags"])
    db.add(doc)
    db.commit()
    return doc


@router.get("/documents", response_model=list[DocumentOut])
def list_documents(user: str = Depends(current_user), db: Session = Depends(get_db)):
    return db.scalars(select(Document).where(Document.owner == user).order_by(Document.created_at.desc())).all()


@router.delete("/documents/{doc_id}", status_code=204)
def delete_document(doc_id: str, user: str = Depends(current_user), db: Session = Depends(get_db)):
    doc = db.get(Document, doc_id)
    if doc is None or doc.owner != user:
        raise HTTPException(404, "Document introuvable.")
    get_rag_service().delete_document(doc_id)
    pdf = get_settings().documents_dir / user / f"{doc_id}.pdf"
    pdf.unlink(missing_ok=True)
    db.delete(doc)
    db.commit()


@router.post("/rag/query")
def rag_query(req: RAGQuery, user: str = Depends(current_user)):
    try:
        question = clean_text(req.question, 2000)
        rag = get_rag_service()
        if req.use_rag:
            return rag.answer(question, user, req.doc_ids, req.provider, req.model)
        return rag.answer_without_rag(question, req.provider, req.model)
    except ValidationError as exc:
        raise HTTPException(400, str(exc)) from exc
    except LLMError as exc:
        raise HTTPException(502, str(exc)) from exc
