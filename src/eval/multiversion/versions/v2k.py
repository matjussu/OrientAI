"""La v2k : la v2j corrigée après son banc de recette du 13/10 (décision de Matteo 12358, REGLE.md §9 du tag
2026-10-13_recette_v2j) : consigne du filtre resserrée, encart doux pour un léger du modèle seul, pas de source sous un
texte figé. Même construction que la v2j (`versions/v2j.py`) ; `demarrer()` refuse si une empreinte diffère
d'`ATTENDU_V2K`. Aucun banc payant sans go de Matteo."""
from __future__ import annotations

from src.eval.multiversion.versions.v2j import PART_ERREURS_MAX, TOURS_PREVUS, V2J  # noqa: F401


class V2K(V2J):
    nom = "v2k"
    version_exigee = "v2k"


VERSION = V2K
