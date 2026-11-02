"""La v2v (ordre 2026-11-02-1515, décision de Matteo 14020 et 14022) : la v2t plus l'interrupteur du vérificateur
(docs/verificateur/CONCEPTION-observation.md). Même construction que la v2t (`versions/v2t.py`) ; `demarrer()` refuse si
une empreinte diffère d'`ATTENDU_V2V`. Le mode du vérificateur est celui d'`ORIENTIA_VERIFICATEUR` au lancement du banc
(actif par défaut) : un banc l'écrit dans sa REGLE, et chaque tour le porte dans `trace["verificateur"]`. Aucun banc
payant sans go de Matteo."""
from __future__ import annotations

from src.eval.multiversion.versions.v2j import PART_ERREURS_MAX, TOURS_PREVUS, V2J  # noqa: F401


class V2V(V2J):
    nom = "v2v"
    version_exigee = "v2v"


VERSION = V2V
