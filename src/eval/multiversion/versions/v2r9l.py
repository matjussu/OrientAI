"""Recette du lot du vérificateur des chiffres, bras C (`docs/chiffres/PROPOSITION-recette-lot.md`) : la v2r9 jouée
avec la v9 allégée (« v9l », `docs/cerveau/v2/v9l_depuis_v9.py`, texte validé par Jarvis le 29/10 comme bras C
seulement). Même code, même base, mêmes empreintes de code que la v2r9 (`versions/v2r9.py`) ; seul le prompt change.
"""
from __future__ import annotations

from src.eval.multiversion.versions.v2r9 import PART_ERREURS_MAX, TOURS_PREVUS, V2R9  # noqa: F401

PROMPT_V9L_SHA = "ebf0a7091930"


class V2R9L(V2R9):
    nom = "v2r9l"
    prompt_cle, prompt_sha, go = "v9l", PROMPT_V9L_SHA, "Jarvis 29/10, bras C"


VERSION = V2R9L
