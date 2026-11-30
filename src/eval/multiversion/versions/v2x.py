"""La v2x (consigne v12, ordre 2026-11-30-1950) jouée par le lanceur multi-version : la v2w à l'identique, dont
`demarrer()` exige les empreintes d'`ATTENDU_V2X` (prompt v12, `src_v2_sha` de la branche)."""
from __future__ import annotations

from src.eval.multiversion.versions.v2w import V2W


class V2X(V2W):
    nom = "v2x"
    version_exigee = "v2x"


VERSION = V2X
