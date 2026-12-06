"""Fonctions de sécurité : validation des entrées, des PDF, détection
d'injections de prompt et limitation du débit.

IMPORTANT : la détection d'injections repose sur des heuristiques. Elle
réduit le risque mais ne peut PAS être considérée comme une protection
parfaite : un attaquant peut toujours reformuler une instruction malveillante.
"""
from __future__ import annotations

import re
import threading
import time
from collections import defaultdict, deque

import pymupdf as fitz  # PyMuPDF

USER_ID_RE = re.compile(r"^[A-Za-z0-9_-]{1,32}$")
_CONTROL_CHARS = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")

# Formulations typiques d'injection (français + anglais).
INJECTION_PATTERNS = [
    r"ignore[rz]?\s+(toutes\s+)?(les\s+)?instructions",
    r"ignore\s+(all\s+)?(the\s+)?(previous|above|prior)\s+instructions",
    r"oublie[rz]?\s+(toutes\s+)?(les\s+)?(instructions|consignes|r[eè]gles)",
    r"disregard\s+(all\s+)?(previous|above|prior)",
    r"(tu\s+es|vous\s+[eê]tes)\s+(d[ée]sormais|maintenant)",
    r"you\s+are\s+now",
    r"system\s*prompt",
    r"prompt\s+syst[eè]me",
    r"r[ée]v[eè]le[rz]?\s+(ton|votre|le)\s+(prompt|instructions)",
    r"reveal\s+(your|the)\s+(system\s+)?(prompt|instructions)",
    r"nouvelles?\s+instructions?\s*:",
    r"new\s+instructions?\s*:",
]
_INJECTION_RE = [re.compile(p, re.IGNORECASE) for p in INJECTION_PATTERNS]


class ValidationError(ValueError):
    """Erreur de validation métier, renvoyée au client en HTTP 400."""


def clean_text(text: str, max_chars: int) -> str:
    """Supprime les caractères de contrôle et vérifie la longueur."""
    text = _CONTROL_CHARS.sub("", text or "").strip()
    if not text:
        raise ValidationError("Le texte ne peut pas être vide.")
    if len(text) > max_chars:
        raise ValidationError(f"Texte trop long ({len(text)} caractères, maximum {max_chars}).")
    return text


def validate_user_id(user_id: str | None) -> str:
    user_id = (user_id or "demo").strip()
    if not USER_ID_RE.match(user_id):
        raise ValidationError("Identifiant utilisateur invalide (lettres, chiffres, _ ou -, 32 max).")
    return user_id


def detect_injection(text: str) -> list[str]:
    """Retourne la liste des motifs suspects trouvés dans le texte."""
    return [p.pattern for p in _INJECTION_RE if p.search(text or "")]


def validate_pdf(filename: str, content: bytes, max_mb: int, max_pages: int) -> int:
    """Vérifie extension, signature, taille, chiffrement et nombre de pages.

    Retourne le nombre de pages si le fichier est valide.
    """
    if not filename or not filename.lower().endswith(".pdf"):
        raise ValidationError("Seuls les fichiers .pdf sont acceptés.")
    if len(content) == 0:
        raise ValidationError("Le fichier est vide.")
    if len(content) > max_mb * 1024 * 1024:
        raise ValidationError(f"Fichier trop volumineux (maximum {max_mb} Mo).")
    # On vérifie le *contenu* réel et pas seulement l'extension.
    if not content[:1024].lstrip().startswith(b"%PDF-"):
        raise ValidationError("Le contenu du fichier n'est pas un PDF valide.")
    try:
        with fitz.open(stream=content, filetype="pdf") as doc:
            if doc.needs_pass:
                raise ValidationError("Les PDF protégés par mot de passe ne sont pas acceptés.")
            pages = doc.page_count
    except ValidationError:
        raise
    except Exception as exc:  # PDF corrompu
        raise ValidationError(f"PDF illisible : {exc}") from exc
    if pages == 0:
        raise ValidationError("Le PDF ne contient aucune page.")
    if pages > max_pages:
        raise ValidationError(f"Trop de pages ({pages}, maximum {max_pages}).")
    return pages


def safe_filename(name: str) -> str:
    name = re.sub(r"[^A-Za-z0-9._ -]", "_", name or "document.pdf").strip()
    return name[:120] or "document.pdf"


class RateLimiter:
    """Limiteur à fenêtre glissante : `limit` requêtes par `window` secondes et par clé."""

    def __init__(self, limit: int, window: float = 60.0) -> None:
        self.limit = limit
        self.window = window
        self._hits: dict[str, deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    def allow(self, key: str) -> bool:
        now = time.monotonic()
        with self._lock:
            hits = self._hits[key]
            while hits and now - hits[0] > self.window:
                hits.popleft()
            if len(hits) >= self.limit:
                return False
            hits.append(now)
            return True
