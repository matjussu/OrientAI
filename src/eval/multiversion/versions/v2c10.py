"""Fumée du lot C (CONTRAT-lotC, section 8, palier 0) : le v2c avec une échéance forcée à 10 s, pour voir une réponse
de secours dans des conditions réelles d'API. Jamais jouée sur un banc de mesure."""
from __future__ import annotations

from src.eval.multiversion.versions.v2c import V2C


class V2C10(V2C):
    nom = "v2c10"
    ECHEANCE = 10.0


VERSION = V2C10
