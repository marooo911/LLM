"""Configuration pytest : environnement isolé, LLM simulé et embeddings factices.

Les tests n'ont besoin ni d'Internet, ni d'Ollama, ni de télécharger un modèle.
"""
import os
import shutil
import sys
import tempfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
TMP = Path(tempfile.mkdtemp(prefix="llmstudio_tests_"))

# Doit être fait AVANT d'importer l'application (la configuration est mise en cache).
os.environ.update({
    "LLM_PROVIDER": "mock",
    "LLM_MODEL": "mock-model",
    "EMBEDDING_MODEL": "fake",
    "DATA_DIR": str(TMP),
    "MIN_RELEVANCE": "0.05",
    "RATE_LIMIT_PER_MINUTE": "1000",
    "MAX_PDF_MB": "1",
})
shutil.copytree(ROOT / "data" / "evaluation", TMP / "evaluation", dirs_exist_ok=True,
                ignore=shutil.ignore_patterns("results"))
sys.path.insert(0, str(ROOT / "backend"))
sys.path.insert(0, str(ROOT / "scripts"))


@pytest.fixture(scope="session")
def client():
    from fastapi.testclient import TestClient
    from app.main import app
    with TestClient(app) as c:
        yield c


@pytest.fixture(scope="session")
def sample_pdf() -> bytes:
    import fitz
    from generate_sample_pdf import PAGES
    doc = fitz.open()
    for text in PAGES:
        page = doc.new_page()
        page.insert_textbox(fitz.Rect(50, 50, 550, 800), text, fontsize=10)
    return doc.tobytes()


def pytest_sessionfinish(session, exitstatus):
    shutil.rmtree(TMP, ignore_errors=True)
