"""Modules 3 (Prompt Lab), 5 (Model Comparison), 2 (démos de l'Information Center)."""
from __future__ import annotations

import time

from fastapi import APIRouter, HTTPException

from app.schemas.schemas import ModelCompare, PromptCompare, PromptRun, TextIn
from app.services.llm_service import LLMError, get_llm_service
from app.services.model_service import CATALOG, get_pedagogy_service
from app.services.prompt_service import EXAMPLES, TECHNIQUES, build_messages, template_variables

router = APIRouter(prefix="/api", tags=["lab"])


# ----------------------------------------------------------- Prompt Lab
@router.get("/prompts/techniques")
def techniques():
    return {"techniques": TECHNIQUES, "examples": EXAMPLES}


def _run_technique(technique: str, req) -> dict:
    messages = build_messages(technique, req.task, req.input, req.few_shot_examples, req.role,
                              getattr(req, "template", ""), getattr(req, "variables", {}))
    try:
        result = get_llm_service().chat(messages, req.provider, req.model, req.temperature)
        return {"technique": technique, "messages": messages, "error": None, **result}
    except LLMError as exc:
        return {"technique": technique, "messages": messages, "error": str(exc), "content": "",
                "latency_ms": None}


@router.post("/prompts/run")
def run_prompt(req: PromptRun):
    try:
        return _run_technique(req.technique, req)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc


@router.post("/prompts/compare")
def compare_prompts(req: PromptCompare):
    try:
        return {"results": [_run_technique(t, req) for t in req.techniques]}
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc


@router.post("/prompts/template-variables")
def template_vars(body: TextIn):
    return {"variables": template_variables(body.text)}


# ----------------------------------------------------------- Model comparison
@router.get("/models/catalog")
def catalog():
    return {"catalog": CATALOG}


@router.post("/models/compare")
def compare_models(req: ModelCompare):
    llm = get_llm_service()
    messages = [{"role": "system", "content": "Réponds en français, de façon concise."},
                {"role": "user", "content": req.question}]
    results = []
    for t in req.targets:
        try:
            r = llm.chat(messages, t.provider, t.model, max_tokens=req.max_tokens)
            results.append({**r, "error": None})
        except LLMError as exc:
            results.append({"provider": t.provider, "model": t.model, "content": "",
                            "latency_ms": None, "error": str(exc)})
    return {"question": req.question, "results": results}


# ----------------------------------------------------------- Démos pédagogiques
def _pedagogy(fn, *args):
    try:
        start = time.perf_counter()
        out = fn(*args)
        return {"result": out, "latency_ms": round((time.perf_counter() - start) * 1000, 1)}
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    except Exception as exc:  # téléchargement impossible, etc.
        raise HTTPException(502, f"Démonstration indisponible : {exc}") from exc


@router.post("/models/tokenize")
def tokenize(body: TextIn):
    model = body.model or "openai-community/gpt2"
    return _pedagogy(get_pedagogy_service().tokenize, body.text, model)


@router.post("/models/fill-mask")
def fill_mask(body: TextIn):
    return _pedagogy(get_pedagogy_service().fill_mask, body.text)


@router.post("/models/attention")
def attention(body: TextIn):
    return _pedagogy(get_pedagogy_service().attention, body.text)
