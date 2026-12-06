"""Éléments d'interface partagés (style, cartes, sélecteur de modèle)."""
from __future__ import annotations

import streamlit as st

from components import api

CSS = """
<style>
.block-container {padding-top: 2rem; max-width: 1200px;}
.llm-card {border: 1px solid rgba(128,128,128,.25); border-radius: 12px; padding: 1rem 1.1rem;
           background: rgba(128,128,128,.06); height: 100%;}
.llm-card h4 {margin: 0 0 .35rem 0; font-size: 1rem;}
.llm-card p {margin: 0; font-size: .9rem; opacity: .85;}
.llm-badge {display:inline-block; padding:.1rem .55rem; border-radius:999px; font-size:.75rem;
            border:1px solid rgba(128,128,128,.35); margin-right:.3rem;}
.llm-source {border-left: 3px solid #6366f1; padding: .4rem .8rem; margin: .4rem 0;
             background: rgba(99,102,241,.07); border-radius: 0 8px 8px 0; font-size: .88rem;}
</style>
"""


def page_header(title: str, subtitle: str = "") -> None:
    st.markdown(CSS, unsafe_allow_html=True)
    st.title(title)
    if subtitle:
        st.caption(subtitle)


def card(title: str, body: str) -> None:
    st.markdown(f'<div class="llm-card"><h4>{title}</h4><p>{body}</p></div>', unsafe_allow_html=True)


def show_error(exc: Exception) -> None:
    st.error(f"⚠️ {exc}")


def model_picker(key: str, label: str = "Modèle") -> tuple[str | None, str | None]:
    """Sélecteur fournisseur + modèle basé sur ce que le backend déclare disponible."""
    h = api.health()
    if not h:
        st.warning("Backend injoignable.")
        return None, None
    runtime = h["runtime"]
    providers = [p for p, info in h["providers"].items() if info["available"]] or [runtime["provider"]]
    default_p = providers.index(runtime["provider"]) if runtime["provider"] in providers else 0
    c1, c2 = st.columns(2)
    provider = c1.selectbox("Fournisseur", providers, index=default_p, key=f"{key}_prov")
    models = h["providers"].get(provider, {}).get("models", []) or [runtime["model"]]
    default_m = models.index(runtime["model"]) if runtime["model"] in models else 0
    model = c2.selectbox(label, models, index=default_m, key=f"{key}_model")
    return provider, model
