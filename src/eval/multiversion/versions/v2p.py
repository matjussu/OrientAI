"""La v2p (ordre 2026-10-26-1800, option A de Matteo 13542-13543) : la v2n (lot 1 éco-gestion, prompt v8, base reconstruite
avec les décisions 13521) plus la liste d'outils compactée L2 du lot vitesse ; L3 éteint (PLAFOND_ACTIF). Même
construction que la v2l (`versions/v2l.py`) ; `demarrer()` refuse si une empreinte diffère d'`ATTENDU_V2P`. Au banc, la
date de la note est figée par ORIENTIA_DATE_FIGEE, écrite dans la REGLE. Aucun banc payant sans go de Matteo."""
from __future__ import annotations

from src.eval.multiversion.versions.v2j import PART_ERREURS_MAX, TOURS_PREVUS, V2J  # noqa: F401


class V2P(V2J):
    nom = "v2p"
    version_exigee = "v2p"


VERSION = V2P
