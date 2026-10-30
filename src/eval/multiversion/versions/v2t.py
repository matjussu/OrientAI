"""La v2t (lot Dauphine, ordre 2026-10-30-0840, avenant F1) : la v2s qui sert la base du lot Dauphine et F1
(docs/universites/dauphine/lot/). Même construction que la v2s (`versions/v2s.py`) ; `demarrer()` refuse si une empreinte
diffère d'`ATTENDU_V2T` (« a_relever » tant que le back n'est pas gelé). Aucun banc payant sans go de Matteo (plafond de
recette 16,50 USD, Matteo 13835)."""
from __future__ import annotations

from src.eval.multiversion.versions.v2j import PART_ERREURS_MAX, TOURS_PREVUS, V2J  # noqa: F401


class V2T(V2J):
    nom = "v2t"
    version_exigee = "v2t"


VERSION = V2T
