"""Service d'embeddings : transforme un texte en vecteur dense.

Par défaut : Sentence-Transformers multilingue (adapté au français).
Le modèle spécial `fake` produit des vecteurs déterministes par hachage :
il sert uniquement aux tests automatisés (rapides et hors ligne).
"""
from __future__ import annotations

import hashlib
import math
import re
import threading

from app.core.config import get_settings


class HashEmbedder:
    """Embedding « sac de mots » haché, normalisé L2. Pour les tests uniquement."""

    dim = 256

    def encode(self, texts: list[str]) -> list[list[float]]:
        vectors = []
        for text in texts:
            v = [0.0] * self.dim
            for word in re.findall(r"\w+", text.lower()):
                h = int(hashlib.md5(word.encode()).hexdigest(), 16)
                v[h % self.dim] += 1.0
            norm = math.sqrt(sum(x * x for x in v)) or 1.0
            vectors.append([x / norm for x in v])
        return vectors


class SentenceTransformerEmbedder:
    def __init__(self, model_name: str) -> None:
        from sentence_transformers import SentenceTransformer
        self.model = SentenceTransformer(model_name)

    def encode(self, texts: list[str]) -> list[list[float]]:
        # normalize_embeddings=True -> produit scalaire = similarité cosinus
        return self.model.encode(texts, normalize_embeddings=True, batch_size=32,
                                 show_progress_bar=False).tolist()


class EmbeddingService:
    def __init__(self, model_name: str) -> None:
        self.model_name = model_name
        self._impl = None
        self._lock = threading.Lock()

    def _get(self):
        with self._lock:
            if self._impl is None:
                self._impl = HashEmbedder() if self.model_name == "fake" else \
                    SentenceTransformerEmbedder(self.model_name)
            return self._impl

    def embed(self, texts: list[str]) -> list[list[float]]:
        return self._get().encode(texts)

    def embed_one(self, text: str) -> list[float]:
        return self.embed([text])[0]

    @staticmethod
    def cosine(a: list[float], b: list[float]) -> float:
        dot = sum(x * y for x, y in zip(a, b))
        na = math.sqrt(sum(x * x for x in a)) or 1.0
        nb = math.sqrt(sum(y * y for y in b)) or 1.0
        return dot / (na * nb)


_service: EmbeddingService | None = None


def get_embedding_service() -> EmbeddingService:
    global _service
    if _service is None:
        _service = EmbeddingService(get_settings().embedding_model)
    return _service
