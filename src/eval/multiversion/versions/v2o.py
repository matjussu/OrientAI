"""La v2o : la v2l plus le lot vitesse (ordre 2026-10-26-1425, go de Matteo 13512) : liste d'outils compactée (L2,
B119) et plafond de sortie par appel avec repli (L3, `src/v2/pipeline.py`, PLAFOND_SORTIE). Même construction que la
v2l (`versions/v2l.py`) ; `demarrer()` refuse si une empreinte diffère d'`ATTENDU_V2O`. Au banc, la date de la note est
figée par ORIENTIA_DATE_FIGEE, écrite dans la REGLE. Aucun banc payant sans go de Matteo."""
from __future__ import annotations

from src.eval.multiversion.versions.v2j import PART_ERREURS_MAX, TOURS_PREVUS, V2J  # noqa: F401


class V2O(V2J):
    nom = "v2o"
    version_exigee = "v2o"


VERSION = V2O
