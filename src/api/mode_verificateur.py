"""Mode du vérificateur servi : l'interrupteur de l'ordre 2026-11-02-1515 (décision de Matteo 14020 et 14022, option A).

- `actif` (défaut) : le comportement d'avant, inchangé : réécriture, retrait de phrase, lecture d'office.
- `observation` : les contrôles tournent sur le brouillon, mais n'agissent plus ; le brouillon est servi, et ce que le
  vérificateur aurait fait est noté dans la trace du tour et dans son journal (`src/v2/pipeline.py`, `_observer` et
  `resume_verificateur`).

Pourquoi : recette v2t du 30/10, 23 réécritures pour rien sur 28 (360 s sur 460) ; bancs v2s, v2t et v2u, 72 sur 97,
pour 4 vrais défauts arrêtés en 382 tours. Conception, inventaire et retour arrière : docs/verificateur/
CONCEPTION-observation.md.

Choix par `ORIENTIA_VERIFICATEUR`, lu UNE fois au démarrage (`src/api/v2.py`, `demarrer`), comme `ORIENTIA_CERVEAU`
(`src/api/cerveau.py`) : c'est le seul endroit qui le lit ; le pipeline reçoit le mode en paramètre. Revenir au mode actif
ne demande aucun changement de code : la variable, puis un déploiement du même code (chez Railway, poser une variable
déploie le dernier commit de `main` ; procédure : docs/verificateur/PROCEDURE-prod-v2v.md). Une valeur inconnue ne coupe
pas le service : le mode actif sert (le comportement mesuré jusqu'ici), et `anomalie` le dit dans `/health`, où le
canary rougit (`scripts/prod/canary_health.py`).
"""
from __future__ import annotations

import os

from src.v2.pipeline import MODES_VERIFICATEUR

VARIABLE = "ORIENTIA_VERIFICATEUR"
DEFAUT = "actif"


def choix() -> dict:
    """Le mode demandé par la variable et celui qui sert vraiment."""
    demande = (os.environ.get(VARIABLE) or DEFAUT).strip()
    if demande in MODES_VERIFICATEUR:
        return {"demande": demande, "mode": demande, "anomalie": None}
    return {"demande": demande, "mode": DEFAUT,
            "anomalie": f"{VARIABLE}={demande!r} inconnue ; connues : {', '.join(MODES_VERIFICATEUR)}"}


def sante(c: dict) -> dict:
    """Bloc `verificateur` de `/health` (placé après `cerveau` : l'ordre des clés d'avant est gardé)."""
    return {"mode": c["mode"], "demande": c["demande"], "anomalie": c["anomalie"]}
