"""Point d'entrée FastAPI de LLM Studio.

Lancement (depuis le dossier backend/) :
    uvicorn app.main:app --reload --port 8000
Documentation interactive : http://localhost:8000/docs
"""
from __future__ import annotations

import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api import chat, documents, lab, system
from app.core.config import get_settings
from app.core.security import RateLimiter
from app.database.db import init_db

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger("llm_studio")

settings = get_settings()
init_db()

app = FastAPI(title="LLM Studio API", version="1.0.0",
              description="API de la plateforme pédagogique LLM Studio (chat, RAG, prompt lab, évaluation).")
limiter = RateLimiter(settings.rate_limit_per_minute)


@app.middleware("http")
async def rate_limit(request: Request, call_next):
    # Limitation du débit sur les routes coûteuses (génération / indexation).
    if request.method == "POST" and request.url.path.startswith("/api"):
        key = request.headers.get("x-user-id") or (request.client.host if request.client else "anon")
        if not limiter.allow(key):
            return JSONResponse(status_code=429, content={"detail": "Trop de requêtes, réessayez dans une minute."})
    return await call_next(request)


@app.exception_handler(Exception)
async def unhandled(request: Request, exc: Exception):
    # On journalise le détail côté serveur, sans l'exposer au client.
    logger.exception("Erreur non gérée sur %s", request.url.path)
    return JSONResponse(status_code=500, content={"detail": "Erreur interne du serveur."})


for module in (system, chat, documents, lab):
    app.include_router(module.router)


@app.get("/")
def root():
    return {"app": settings.app_name, "docs": "/docs"}
