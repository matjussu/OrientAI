"""La v2l : la v2k après son banc de recette du 13/10 (échec sur D1b ; suite décidée par Matteo, 12368) : consigne v7.1,
période d'un montant lue dans sa proposition, note de date, contrôle des absences (fiches non lues, absence d'une
valeur). Même construction que la v2k (`versions/v2k.py`) ; `demarrer()` refuse si une empreinte diffère
d'`ATTENDU_V2L`. Au banc, la date de la note est figée par ORIENTIA_DATE_FIGEE, écrite dans la REGLE. Aucun banc
payant sans go de Matteo."""
from __future__ import annotations

from src.eval.multiversion.versions.v2j import PART_ERREURS_MAX, TOURS_PREVUS, V2J  # noqa: F401


class V2L(V2J):
    nom = "v2l"
    version_exigee = "v2l"


VERSION = V2L
