"""La v2q (lot vitesse 2, piste 1, ordre 2026-10-27-0735, go de Matteo 13598) : la v2p plus `reasoning_effort` « none »
au premier appel du tour, chez Scaleway seulement (`src/api/v2.py`, `avec_premier_sans_reflexion`). Même construction
que la v2p (`versions/v2p.py`) ; `demarrer()` refuse si une empreinte diffère d'`ATTENDU_V2Q`. Au banc, la date de la
note est figée par ORIENTIA_DATE_FIGEE, écrite dans la REGLE. Aucun banc payant sans go de Matteo."""
from __future__ import annotations

from src.eval.multiversion.versions.v2j import PART_ERREURS_MAX, TOURS_PREVUS, V2J  # noqa: F401


class V2Q(V2J):
    nom = "v2q"
    version_exigee = "v2q"


VERSION = V2Q
