"""Expérience « sans RAG vs avec RAG » exécutée hors interface.

1. indexe le PDF de démonstration pour l'utilisateur `experiment` ;
2. pose les 14 questions du jeu `novatech_rag` en mode no_rag puis rag ;
3. écrit les résultats réels dans docs/resultats_experience.md et un CSV.

Usage : python scripts/run_experiment.py [--provider huggingface] [--model Qwen/Qwen2.5-0.5B-Instruct]
"""
import argparse
import json
import platform
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.database.db import Document, SessionLocal, init_db  # noqa: E402
from app.services.embedding_service import get_embedding_service  # noqa: E402
from app.services.evaluation_service import EvaluationService  # noqa: E402
from app.services.llm_service import get_llm_service  # noqa: E402
from app.services.rag_service import get_rag_service  # noqa: E402

USER = "experiment"
PDF = ROOT / "data" / "samples" / "novatech_teletravail.pdf"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--provider")
    parser.add_argument("--model")
    parser.add_argument("--dataset", default="novatech_rag")
    args = parser.parse_args()

    init_db()
    llm, rag = get_llm_service(), get_rag_service()
    provider = args.provider or llm.runtime.provider
    model = args.model or llm.runtime.model

    # Indexation (on supprime d'abord les anciens documents de l'utilisateur d'expérience)
    with SessionLocal() as db:
        for d in db.query(Document).filter(Document.owner == USER).all():
            rag.delete_document(d.id)
            db.delete(d)
        db.commit()
        t0 = time.perf_counter()
        info = rag.index_document("experiment-doc", USER, PDF.name, PDF.read_bytes())
        index_s = time.perf_counter() - t0
        db.add(Document(id="experiment-doc", owner=USER, filename=PDF.name, pages=info["pages"],
                        chunks=info["chunks"], size_bytes=PDF.stat().st_size,
                        injection_flags=info["injection_flags"]))
        db.commit()
    print(f"Indexé : {info} en {index_s:.1f} s")

    service = EvaluationService(rag, get_embedding_service())
    t0 = time.perf_counter()
    out = service.run(args.dataset, USER, ["no_rag", "rag"], ["experiment-doc"], provider, model)
    total_s = time.perf_counter() - t0

    stamp = datetime.now().strftime("%Y%m%d_%H%M")
    csv_path = service.export_csv(int(stamp.replace("_", "")[-8:]), out["results"])
    json_path = ROOT / "docs" / f"resultats_experience_{stamp}.json"
    json_path.write_text(json.dumps({"provider": provider, "model": model, "index": info,
                                     "index_seconds": round(index_s, 2), "total_seconds": round(total_s, 1),
                                     **out}, ensure_ascii=False, indent=2), encoding="utf-8")

    s = out["summary"]
    label = {"no_rag": "Sans RAG", "rag": "Avec RAG"}
    fmt = lambda v: "—" if v is None else f"{v:.3f}"  # noqa: E731
    lines = [
        "# Résultats de l'expérience « sans RAG vs avec RAG »", "",
        f"- Date d'exécution : {datetime.now():%d/%m/%Y %H:%M}",
        f"- Machine : {platform.processor() or platform.machine()} — {platform.system()} {platform.release()}",
        f"- Modèle : `{provider} · {model}` — température {llm.runtime.temperature}, top-k {llm.runtime.top_k}, "
        f"seuil {llm.runtime.min_relevance}",
        f"- Embeddings : `{get_embedding_service().model_name}`",
        f"- Document : {PDF.name} — {info['pages']} pages, {info['chunks']} chunks, "
        f"{info['injection_flags']} passage(s) suspect(s), indexé en {index_s:.1f} s",
        f"- Durée totale de l'évaluation : {total_s:.0f} s", "",
        "## Synthèse", "",
        "| Mode | F1 lexical | Similarité sémantique | Mots-clés | Refus correct | Bonne page | Latence moy. (s) | Erreurs |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for m, v in s.items():
        lines.append(f"| {label[m]} | {fmt(v['token_f1'])} | {fmt(v['semantic_sim'])} | {fmt(v['keyword_recall'])} | "
                     f"{fmt(v['refusal_correct'])} | {fmt(v['source_hit'])} | "
                     f"{(v['latency_ms'] or 0) / 1000:.2f} | {v['errors']} |")
    lines += ["", "## Détail par question", "",
              "| ID | Mode | Réponse (extrait) | F1 | Mots-clés | Refus correct | Pages |", "|---|---|---|---|---|---|---|"]
    for r in out["results"]:
        ans = (r["answer"] or r["error"] or "").replace("\n", " ").replace("|", "/")[:160]
        lines.append(f"| {r['id']} | {label[r['mode']]} | {ans} | {fmt(r['token_f1'])} | {fmt(r['keyword_recall'])} | "
                     f"{fmt(r['refusal_correct'])} | {', '.join(map(str, r['pages'])) or '—'} |")
    md = ROOT / "docs" / "resultats_experience.md"
    md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[:20]))
    print(f"\nÉcrit : {md}\n        {json_path}\n        {csv_path}")


if __name__ == "__main__":
    main()
