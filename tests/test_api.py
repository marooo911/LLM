"""Tests d'intégration de l'API (FastAPI TestClient + LLM mock + ChromaDB réel)."""

ALICE = {"X-User-Id": "alice"}
BOB = {"X-User-Id": "bob"}


def test_health(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["runtime"]["provider"] == "mock"


# ---------------------------------------------------------------- chat
def test_chat_lifecycle(client):
    conv = client.post("/api/conversations", headers=ALICE).json()
    r = client.post(f"/api/conversations/{conv['id']}/messages", json={"content": "Qu'est-ce qu'un LLM ?"},
                    headers=ALICE)
    assert r.status_code == 200
    assert r.json()["role"] == "assistant" and "mock" in r.json()["content"]

    msgs = client.get(f"/api/conversations/{conv['id']}/messages", headers=ALICE).json()
    assert [m["role"] for m in msgs] == ["user", "assistant"]
    convs = client.get("/api/conversations", headers=ALICE).json()
    assert convs[0]["title"].startswith("Qu'est-ce qu'un LLM")

    # isolation : Bob ne voit pas la conversation d'Alice
    assert client.get(f"/api/conversations/{conv['id']}/messages", headers=BOB).status_code == 404

    assert client.delete(f"/api/conversations/{conv['id']}", headers=ALICE).status_code == 204
    assert client.get(f"/api/conversations/{conv['id']}/messages", headers=ALICE).status_code == 404


def test_chat_streaming(client):
    conv = client.post("/api/conversations", headers=ALICE).json()
    with client.stream("POST", f"/api/conversations/{conv['id']}/messages/stream",
                       json={"content": "Bonjour"}, headers=ALICE) as r:
        text = "".join(r.iter_text())
    assert "Bonjour" in text
    msgs = client.get(f"/api/conversations/{conv['id']}/messages", headers=ALICE).json()
    assert len(msgs) == 2


def test_chat_validation_errors(client):
    conv = client.post("/api/conversations", headers=ALICE).json()
    assert client.post(f"/api/conversations/{conv['id']}/messages", json={"content": ""},
                       headers=ALICE).status_code == 422
    assert client.post(f"/api/conversations/{conv['id']}/messages", json={"content": "   "},
                       headers=ALICE).status_code == 400
    assert client.get("/api/conversations", headers={"X-User-Id": "bad id!"}).status_code == 400


def test_unknown_provider_is_clean_error(client):
    conv = client.post("/api/conversations", headers=ALICE).json()
    r = client.post(f"/api/conversations/{conv['id']}/messages",
                    json={"content": "test", "provider": "inexistant"}, headers=ALICE)
    assert r.status_code == 502


# ---------------------------------------------------------------- RAG
def test_rag_upload_query_delete(client, sample_pdf):
    r = client.post("/api/documents", files={"file": ("charte.pdf", sample_pdf, "application/pdf")}, headers=ALICE)
    assert r.status_code == 201, r.text
    doc = r.json()
    assert doc["pages"] == 4 and doc["chunks"] >= 4
    assert doc["injection_flags"] >= 1  # l'injection de la page 3 est détectée

    r = client.post("/api/rag/query", json={"question": "Quel délai pour déposer une demande sur NovaRH ?"},
                    headers=ALICE)
    body = r.json()
    assert r.status_code == 200 and body["sources"]
    assert 2 in {s["page"] for s in body["sources"]}

    # contrôle d'accès : Bob n'a aucun document -> aucune source, refus explicite
    r = client.post("/api/rag/query", json={"question": "Quel délai pour NovaRH ?"}, headers=BOB)
    assert r.json()["sources"] == [] and "insuffisante" in r.json()["answer"].lower()

    assert client.delete(f"/api/documents/{doc['id']}", headers=BOB).status_code == 404
    assert client.delete(f"/api/documents/{doc['id']}", headers=ALICE).status_code == 204
    assert client.get("/api/documents", headers=ALICE).json() == []


def test_rag_rejects_invalid_files(client):
    r = client.post("/api/documents", files={"file": ("x.pdf", b"not a pdf at all", "application/pdf")},
                    headers=ALICE)
    assert r.status_code == 400
    big = b"%PDF-1.4\n" + b"0" * (1024 * 1024 + 10)
    r = client.post("/api/documents", files={"file": ("big.pdf", big, "application/pdf")}, headers=ALICE)
    assert r.status_code == 400 and "volumineux" in r.json()["detail"]


def test_query_without_rag(client):
    r = client.post("/api/rag/query", json={"question": "Bonjour", "use_rag": False}, headers=ALICE)
    assert r.status_code == 200 and r.json()["sources"] == []


# ---------------------------------------------------------------- Prompt lab / models
def test_prompt_compare(client):
    r = client.post("/api/prompts/compare", json={"techniques": ["zero_shot", "few_shot", "chain_of_thought"],
                                                  "task": "Classe le sentiment", "input": "Génial"})
    results = r.json()["results"]
    assert r.status_code == 200 and len(results) == 3 and all(x["error"] is None for x in results)


def test_prompt_unknown_technique(client):
    r = client.post("/api/prompts/run", json={"technique": "magic", "task": "t", "input": "i"})
    assert r.status_code == 400


def test_model_compare_reports_errors_per_model(client):
    r = client.post("/api/models/compare", json={"question": "Bonjour", "targets": [
        {"provider": "mock", "model": "mock-model"}, {"provider": "nope", "model": "x"}]})
    res = r.json()["results"]
    assert res[0]["error"] is None and res[1]["error"]


def test_settings_update(client):
    r = client.put("/api/settings", json={"temperature": 0.7, "top_k": 3})
    assert r.json()["temperature"] == 0.7 and r.json()["top_k"] == 3
    assert client.put("/api/settings", json={"provider": "inconnu"}).status_code == 400
    assert client.put("/api/settings", json={"temperature": 5}).status_code == 422
    client.put("/api/settings", json={"temperature": 0.3, "top_k": 4})


# ---------------------------------------------------------------- évaluation
def test_evaluation_run_and_annotations(client, sample_pdf):
    doc = client.post("/api/documents", files={"file": ("charte.pdf", sample_pdf, "application/pdf")},
                      headers=ALICE).json()
    r = client.post("/api/evaluation/run", json={"dataset": "novatech_rag", "modes": ["no_rag", "rag"],
                                                 "doc_ids": [doc["id"]]}, headers=ALICE)
    assert r.status_code == 200, r.text
    body = r.json()
    assert set(body["summary"]) == {"no_rag", "rag"}
    assert body["summary"]["rag"]["n"] == 14
    run_id = body["id"]
    r = client.put(f"/api/evaluation/runs/{run_id}/annotations", json={"annotations": [
        {"key": "Q01|rag", "exactitude": 5, "pertinence": 5, "coherence": 4, "langue": 5}]}, headers=ALICE)
    assert r.json()["annotations"]["Q01|rag"]["exactitude"] == 5
    assert client.get(f"/api/evaluation/runs/{run_id}", headers=BOB).status_code == 404
    stats = client.get("/api/stats", headers=ALICE).json()
    assert stats["evaluation_runs"] >= 1 and stats["documents"] >= 1


def test_rate_limit_middleware():
    from app.main import limiter
    old = limiter.limit
    limiter.limit = 0
    try:
        from fastapi.testclient import TestClient
        from app.main import app
        r = TestClient(app).post("/api/conversations", headers={"X-User-Id": "spammer"})
        assert r.status_code == 429
    finally:
        limiter.limit = old
