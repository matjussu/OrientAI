"""Le cerveau v2 du lot C (`docs/cerveau/lotC/CONTRAT-lotC.md`, décisions de Matteo 10846) : le v2e4, plus une échéance
de 120 s par message, sans nouvel essai après un dépassement de temps, et une réponse de secours écrite par le code à
l'échéance (C1 = c, C2 = b). Les ex æquo au meilleur score (C4) et le lexique d'absence (C5) sont dans les outils et le
vérificateur, communs à toutes les versions v2."""
from __future__ import annotations

from src.eval.multiversion.versions.v2e4 import V2E4
from src.v2.pipeline import ECHEANCE_S


class V2C(V2E4):
    nom = "v2c"
    ECHEANCE = ECHEANCE_S


VERSION = V2C
