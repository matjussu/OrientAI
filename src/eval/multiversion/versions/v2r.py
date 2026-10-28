"""La v2r (train P1 de la couverture totale, ordre 2026-10-27-1915) : la v2p qui sert la base L3 (docs/couverture/p1/).
Même construction que la v2p (`versions/v2p.py`) ; `demarrer()` refuse si une empreinte diffère d'`ATTENDU_V2R`. Au
banc, la date de la note est figée par ORIENTIA_DATE_FIGEE, écrite dans la REGLE. Aucun banc payant sans go de Matteo."""
from __future__ import annotations

from src.eval.multiversion.versions.v2j import PART_ERREURS_MAX, TOURS_PREVUS, V2J  # noqa: F401


class V2R(V2J):
    nom = "v2r"
    version_exigee = "v2r"


VERSION = V2R
