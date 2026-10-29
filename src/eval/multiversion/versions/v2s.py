"""La v2s (train P2 de la couverture totale, ordre 2026-10-28-0840) : la v2r qui sert la base P2 (docs/couverture/p2/).
Même construction que la v2r (`versions/v2r.py`) ; `demarrer()` refuse si une empreinte diffère d'`ATTENDU_V2S`. Au
banc, la date de la note est figée par ORIENTIA_DATE_FIGEE, écrite dans la REGLE. Aucun banc payant sans go de Matteo
(go 13774 du 29/10 pour la recette P2)."""
from __future__ import annotations

from src.eval.multiversion.versions.v2j import PART_ERREURS_MAX, TOURS_PREVUS, V2J  # noqa: F401


class V2S(V2J):
    nom = "v2s"
    version_exigee = "v2s"


VERSION = V2S
