"""Dépendances partagées des routes."""
from fastapi import Header, HTTPException

from app.core.security import ValidationError, validate_user_id


def current_user(x_user_id: str | None = Header(default=None)) -> str:
    """Identifie l'utilisateur via l'en-tête X-User-Id.

    Contrôle d'accès simplifié (projet pédagogique mono-poste) : chaque
    conversation/document est rattaché à son propriétaire et filtré par lui.
    Une vraie authentification (mot de passe haché + jeton) est une perspective.
    """
    try:
        return validate_user_id(x_user_id)
    except ValidationError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
