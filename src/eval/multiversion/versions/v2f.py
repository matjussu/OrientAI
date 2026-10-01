"""Le cerveau v2 du lot B « forme » (`docs/forme/CONTRAT-forme-lotB.md` v1.0, choix de Matteo 11080) : le v2e5, plus
le prompt v4 (la ligne 58 devient la consigne du marqueur `[[id]]`, L3 = P-a), la désignation des formations lue sur
le texte final (`src/v2/designation.py`) et les étapes lisibles (rappel avant et après chaque outil, phrases corrigées).
La désignation et les étapes vivent dans `src/v2/pipeline.py` pour toutes les versions ; seul le prompt distingue v2f
de v2e5, dont le prompt v3 ne demande aucun marqueur."""
from __future__ import annotations

from src.eval.multiversion.versions.v2e5 import V2E5


class V2F(V2E5):
    nom = "v2f"
    PROMPT = "v4"


VERSION = V2F
