"""Santé, paramètres, statistiques du Dashboard et Evaluation Center (module 6)."""
from __future__ import annotations

import json
from dataclasses import asdict

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import current_user
from app.database.db import Conversation, Document, EvaluationRun, Message, get_db
from app.schemas.schemas import AnnotationsIn, EvaluationRequest, SettingsUpdate
from app.services.embedding_service import get_embedding_service
from app.services.evaluation_service import EvaluationService, list_datasets
from app.services.llm_service import LLMError, get_llm_service
from app.services.rag_service import get_rag_service

router = APIRouter(prefix="/api", tags=["system"])


@router.get("/health")
def health():
    llm = get_llm_service()
    return {"status": "ok", "runtime": asdict(llm.runtime), "providers": llm.status()}


@router.get("/settings")
def get_runtime_settings():
    return asdict(get_llm_service().runtime)


@router.put("/settings")
def update_settings(body: SettingsUpdate):
    try:
        return asdict(get_llm_service().update_runtime(**body.model_dump(exclude_none=True)))
    except LLMError as exc:
        raise HTTPException(400, str(exc)) from exc


@router.get("/stats")
def stats(user: str = Depends(current_user), db: Session = Depends(get_db)):
    conv_ids = select(Conversation.id).where(Conversation.owner == user)
    avg_latency = db.scalar(select(func.avg(Message.latency_ms)).where(
        Message.conversation_id.in_(conv_ids), Message.role == "assistant"))
    last_run = db.scalars(select(EvaluationRun).where(EvaluationRun.owner == user)
                          .order_by(EvaluationRun.created_at.desc()).limit(1)).first()
    per_model = db.execute(
        select(Message.model, func.count(), func.avg(Message.latency_ms))
        .where(Message.conversation_id.in_(conv_ids), Message.role == "assistant")
        .group_by(Message.model)).all()
    return {
        "conversations": db.scalar(select(func.count()).select_from(Conversation).where(Conversation.owner == user)),
        "messages": db.scalar(select(func.count()).select_from(Message).where(Message.conversation_id.in_(conv_ids))),
        "documents": db.scalar(select(func.count()).select_from(Document).where(Document.owner == user)),
        "chunks": db.scalar(select(func.coalesce(func.sum(Document.chunks), 0)).where(Document.owner == user)),
        "evaluation_runs": db.scalar(select(func.count()).select_from(EvaluationRun).where(EvaluationRun.owner == user)),
        "avg_latency_ms": round(avg_latency, 1) if avg_latency else None,
        "per_model": [{"model": m or "?", "answers": n, "avg_latency_ms": round(l or 0, 1)} for m, n, l in per_model],
        "last_evaluation": json.loads(last_run.summary_json) if last_run else None,
    }


# ----------------------------------------------------------- Evaluation
@router.get("/evaluation/datasets")
def datasets():
    return {"datasets": list_datasets()}


@router.post("/evaluation/run")
def run_evaluation(req: EvaluationRequest, user: str = Depends(current_user), db: Session = Depends(get_db)):
    if not set(req.modes) <= {"rag", "no_rag"}:
        raise HTTPException(400, "Modes autorisés : rag, no_rag.")
    service = EvaluationService(get_rag_service(), get_embedding_service())
    try:
        out = service.run(req.dataset, user, req.modes, req.doc_ids, req.provider, req.model)
    except FileNotFoundError as exc:
        raise HTTPException(404, str(exc)) from exc
    llm = get_llm_service()
    run = EvaluationRun(owner=user, dataset=req.dataset, provider=req.provider or llm.runtime.provider,
                        model=req.model or llm.runtime.model,
                        results_json=json.dumps(out["results"], ensure_ascii=False),
                        summary_json=json.dumps(out["summary"]))
    db.add(run)
    db.commit()
    csv_path = EvaluationService.export_csv(run.id, out["results"])
    return {"id": run.id, "csv": csv_path.name, **out}


def _run_out(run: EvaluationRun) -> dict:
    return {"id": run.id, "dataset": run.dataset, "provider": run.provider, "model": run.model,
            "created_at": run.created_at, "summary": json.loads(run.summary_json),
            "results": json.loads(run.results_json), "annotations": json.loads(run.annotations_json or "{}")}


@router.get("/evaluation/runs")
def list_runs(user: str = Depends(current_user), db: Session = Depends(get_db)):
    runs = db.scalars(select(EvaluationRun).where(EvaluationRun.owner == user)
                      .order_by(EvaluationRun.created_at.desc())).all()
    return [{"id": r.id, "dataset": r.dataset, "provider": r.provider, "model": r.model,
             "created_at": r.created_at, "summary": json.loads(r.summary_json)} for r in runs]


@router.get("/evaluation/runs/{run_id}")
def get_run(run_id: int, user: str = Depends(current_user), db: Session = Depends(get_db)):
    run = db.get(EvaluationRun, run_id)
    if run is None or run.owner != user:
        raise HTTPException(404, "Évaluation introuvable.")
    return _run_out(run)


@router.put("/evaluation/runs/{run_id}/annotations")
def annotate(run_id: int, body: AnnotationsIn, user: str = Depends(current_user), db: Session = Depends(get_db)):
    run = db.get(EvaluationRun, run_id)
    if run is None or run.owner != user:
        raise HTTPException(404, "Évaluation introuvable.")
    current = json.loads(run.annotations_json or "{}")
    for a in body.annotations:
        current[a.key] = a.model_dump(exclude={"key"})
    run.annotations_json = json.dumps(current, ensure_ascii=False)
    db.commit()
    return {"annotations": current}
