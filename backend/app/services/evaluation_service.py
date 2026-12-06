"""Evaluation Center : exécute un jeu de questions avec et/ou sans RAG et
calcule des métriques automatiques.

Métriques (toutes entre 0 et 1, sauf la latence) :
- token_f1        : recouvrement de mots avec la réponse de référence (style SQuAD).
- semantic_sim    : similarité cosinus entre embeddings réponse/référence.
- keyword_recall  : proportion des mots-clés attendus présents dans la réponse.
- refusal_correct : 1 si le système refuse quand il le faut ET répond quand il le peut.
- source_hit      : (RAG) 1 si une page attendue figure parmi les sources citées.
- latency_ms      : temps de génération mesuré.

Limites : ces métriques sont des approximations. Une réponse juste mais
formulée autrement peut avoir un F1 faible ; une réponse fausse qui reprend
les mots-clés peut obtenir un bon score. D'où la grille d'annotation humaine.
"""
from __future__ import annotations

import csv
import json
import re
import statistics
import unicodedata
from collections import Counter
from pathlib import Path

from app.core.config import get_settings
from app.services.embedding_service import EmbeddingService
from app.services.rag_service import RAGService

STOPWORDS = set("""le la les l un une des de du d et ou à au aux en dans par pour sur avec est
sont a ont ce cette ces qui que qu il elle ils elles on se sa son ses leur leurs ne pas plus
the a an of to in is are""".split())

REFUSAL_PATTERNS = [r"information insuffisante", r"ne (contien|trouv|dispos|mentionn)\w*\s+pas",
                    r"pas d.information", r"aucune information", r"je ne sais pas"]


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFD", text.lower())
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")  # retire les accents
    return re.sub(r"[^a-z0-9 ]", " ", text)


def tokens(text: str) -> list[str]:
    return [t for t in normalize(text).split() if t not in STOPWORDS]


def token_f1(prediction: str, reference: str) -> float:
    p, r = tokens(prediction), tokens(reference)
    if not p or not r:
        return 0.0
    common = sum((Counter(p) & Counter(r)).values())
    if common == 0:
        return 0.0
    precision, recall = common / len(p), common / len(r)
    return round(2 * precision * recall / (precision + recall), 4)


def keyword_recall(prediction: str, keywords: list[str]) -> float:
    if not keywords:
        return 1.0
    norm = normalize(prediction)
    return round(sum(1 for k in keywords if normalize(k).strip() in norm) / len(keywords), 4)


def is_refusal(text: str) -> bool:
    norm = normalize(text)
    return any(re.search(p, norm) for p in REFUSAL_PATTERNS)


def load_dataset(name: str) -> dict:
    path = get_settings().evaluation_dir / f"{name}.json"
    if not path.exists():
        raise FileNotFoundError(f"Jeu de test introuvable : {name}")
    return json.loads(path.read_text(encoding="utf-8"))


def list_datasets() -> list[dict]:
    out = []
    for p in sorted(get_settings().evaluation_dir.glob("*.json")):
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
            out.append({"name": p.stem, "title": data.get("title", p.stem),
                        "document": data.get("document"), "questions": len(data.get("questions", []))})
        except (ValueError, OSError):
            continue
    return out


class EvaluationService:
    def __init__(self, rag: RAGService, embedder: EmbeddingService) -> None:
        self.rag = rag
        self.embedder = embedder

    def score(self, q: dict, answer: str, sources: list[dict], latency: float, mode: str) -> dict:
        answerable = q.get("answerable", True)
        refused = is_refusal(answer)
        ref = q.get("reference", "")
        sem = 0.0
        if ref and answerable:
            a, b = self.embedder.embed([answer, ref])
            sem = round(EmbeddingService.cosine(a, b), 4)
        row = {
            "token_f1": token_f1(answer, ref) if answerable else None,
            "semantic_sim": sem if answerable else None,
            "keyword_recall": keyword_recall(answer, q.get("keywords", [])) if answerable else None,
            "refusal_correct": 1.0 if refused != answerable else 0.0,
            "source_hit": None,
            "latency_ms": latency,
        }
        if mode == "rag" and answerable and q.get("expected_pages"):
            pages = {s["page"] for s in sources}
            row["source_hit"] = 1.0 if pages & set(q["expected_pages"]) else 0.0
        return row

    def run(self, dataset_name: str, owner: str, modes: list[str], doc_ids: list[str] | None,
            provider: str | None = None, model: str | None = None) -> dict:
        dataset = load_dataset(dataset_name)
        results = []
        for q in dataset["questions"]:
            for mode in modes:
                try:
                    if mode == "rag":
                        out = self.rag.answer(q["question"], owner, doc_ids, provider, model)
                    else:
                        out = self.rag.answer_without_rag(q["question"], provider, model)
                    metrics = self.score(q, out["answer"], out["sources"], out["latency_ms"], mode)
                    results.append({"id": q["id"], "mode": mode, "question": q["question"],
                                    "reference": q.get("reference", ""), "answerable": q.get("answerable", True),
                                    "answer": out["answer"],
                                    "pages": sorted({s["page"] for s in out["sources"]}),
                                    "error": None, **metrics})
                except Exception as exc:  # une erreur n'arrête pas toute l'évaluation
                    results.append({"id": q["id"], "mode": mode, "question": q["question"],
                                    "reference": q.get("reference", ""), "answerable": q.get("answerable", True),
                                    "answer": "", "pages": [], "error": str(exc),
                                    "token_f1": None, "semantic_sim": None, "keyword_recall": None,
                                    "refusal_correct": None, "source_hit": None, "latency_ms": None})
        return {"results": results, "summary": self.summarize(results)}

    @staticmethod
    def summarize(results: list[dict]) -> dict:
        summary = {}
        for mode in sorted({r["mode"] for r in results}):
            rows = [r for r in results if r["mode"] == mode]
            entry = {"n": len(rows), "errors": sum(1 for r in rows if r["error"])}
            for metric in ("token_f1", "semantic_sim", "keyword_recall", "refusal_correct",
                           "source_hit", "latency_ms"):
                vals = [r[metric] for r in rows if r[metric] is not None]
                entry[metric] = round(statistics.mean(vals), 4) if vals else None
            summary[mode] = entry
        return summary

    @staticmethod
    def export_csv(run_id: int, results: list[dict]) -> Path:
        out_dir = get_settings().evaluation_dir / "results"
        out_dir.mkdir(parents=True, exist_ok=True)
        path = out_dir / f"run_{run_id}.csv"
        if results:
            with path.open("w", newline="", encoding="utf-8-sig") as f:
                writer = csv.DictWriter(f, fieldnames=list(results[0].keys()), delimiter=";")
                writer.writeheader()
                writer.writerows(results)
        return path
