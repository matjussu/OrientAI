"""La v2m (ordre 2026-10-14-1040, mécanismes back) : la v2l plus l'outil calculer, sans citation des documents de
Clairière, avec les faux relevés de l'année et du « sur 100 » corrigés. Même construction que la v2l
(`versions/v2l.py`) ; `demarrer()` refuse si une empreinte diffère d'`ATTENDU_V2M`. Le prompt v8 n'est pas encore là
(v7.1 en attendant) : aucun banc de la v2m avant lui, et aucun banc payant sans go de Matteo."""
from __future__ import annotations

from src.eval.multiversion.versions.v2j import PART_ERREURS_MAX, TOURS_PREVUS, V2J  # noqa: F401


class V2M(V2J):
    nom = "v2m"
    version_exigee = "v2m"


VERSION = V2M
