"""La v2n : la v2l plus le domaine économie-gestion, lot 1 (ordre 2026-10-22-1450) : base neuve, phrase de périmètre
calculée depuis la base (prompt v8, B119), voies de prépa éco (B118). Même construction que la v2l (`versions/v2l.py`) ;
`demarrer()` refuse si une empreinte diffère d'`ATTENDU_V2N`. Aucun banc payant sans go de Matteo."""
from __future__ import annotations

from src.eval.multiversion.versions.v2j import PART_ERREURS_MAX, TOURS_PREVUS, V2J  # noqa: F401


class V2N(V2J):
    nom = "v2n"
    version_exigee = "v2n"


VERSION = V2N
