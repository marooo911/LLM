"""Client HTTP du frontend : toutes les pages passent par ici pour parler au backend."""
from __future__ import annotations

import os

import requests
import streamlit as st

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000").rstrip("/")
TIMEOUT = 600  # la génération locale sur CPU peut être lente


class APIError(Exception):
    pass


def _headers() -> dict:
    return {"X-User-Id": (st.session_state.get("user_id") or "demo").strip() or "demo"}


def _handle(r: requests.Response):
    if r.status_code >= 400:
        try:
            detail = r.json().get("detail", r.text)
        except ValueError:
            detail = r.text
        if isinstance(detail, list):  # erreurs de validation Pydantic
            detail = "; ".join(d.get("msg", str(d)) for d in detail)
        raise APIError(f"{detail} (HTTP {r.status_code})")
    if r.status_code == 204 or not r.content:
        return None
    return r.json()


def get(path: str, **kw):
    try:
        return _handle(requests.get(f"{BACKEND_URL}{path}", headers=_headers(), timeout=TIMEOUT, **kw))
    except requests.ConnectionError as exc:
        raise APIError(f"Backend injoignable sur {BACKEND_URL}. Lancez-le avec uvicorn.") from exc


def post(path: str, json=None, files=None):
    try:
        return _handle(requests.post(f"{BACKEND_URL}{path}", json=json, files=files, headers=_headers(),
                                     timeout=TIMEOUT))
    except requests.ConnectionError as exc:
        raise APIError(f"Backend injoignable sur {BACKEND_URL}. Lancez-le avec uvicorn.") from exc


def put(path: str, json=None):
    try:
        return _handle(requests.put(f"{BACKEND_URL}{path}", json=json, headers=_headers(), timeout=TIMEOUT))
    except requests.ConnectionError as exc:
        raise APIError(f"Backend injoignable sur {BACKEND_URL}.") from exc


def delete(path: str):
    try:
        return _handle(requests.delete(f"{BACKEND_URL}{path}", headers=_headers(), timeout=TIMEOUT))
    except requests.ConnectionError as exc:
        raise APIError(f"Backend injoignable sur {BACKEND_URL}.") from exc


def stream(path: str, json: dict):
    """Générateur de morceaux de texte (pour st.write_stream)."""
    try:
        with requests.post(f"{BACKEND_URL}{path}", json=json, headers=_headers(), stream=True,
                           timeout=TIMEOUT) as r:
            if r.status_code >= 400:
                _handle(r)
            r.encoding = "utf-8"
            for chunk in r.iter_content(chunk_size=None, decode_unicode=True):
                if chunk:
                    yield chunk
    except requests.ConnectionError as exc:
        raise APIError(f"Backend injoignable sur {BACKEND_URL}.") from exc


@st.cache_data(ttl=60, show_spinner=False)
def health() -> dict | None:
    try:
        return _handle(requests.get(f"{BACKEND_URL}/api/health", timeout=20))
    except Exception:
        return None
