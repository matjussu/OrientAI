"""La v2u (chantier vitesse, ordre 2026-10-30-0840, nom fixé par Jarvis) : la v2s avec B305 (garde de temps avant la
réécriture) et L2 (réécriture due aux seuls chiffres sans réflexion ni outils, docs/vitesse/lot3/CONCEPTION-L2.md).
Même construction que la v2s (`versions/v2s.py`) ; `demarrer()` refuse si une empreinte diffère d'`ATTENDU_V2U`. Au banc,
l'échéance longue se pose par ORIENTIA_BANC_ECHEANCE_S (`versions/v2j.py`), écrite dans la REGLE. Aucun banc payant
sans go de Matteo."""
from __future__ import annotations

from src.eval.multiversion.versions.v2j import PART_ERREURS_MAX, TOURS_PREVUS, V2J  # noqa: F401


class V2U(V2J):
    nom = "v2u"
    version_exigee = "v2u"


VERSION = V2U
