"""Racines hors dépôt du projet Clairière, définies en un seul endroit (ordre 2026-11-28-2047).

Le 28/11/2026 (décision de Matteo, Telegram 16047), les dossiers du projet ont été rangés sous `~/projets/clairiere/`
(table : `~/projets/clairiere/LISEZMOI.md`) : `_orientai-ref` est devenu `clairiere/ref`, `OrientAI_Platform` est devenu
`clairiere/site`. Huit lignes du dépôt lisaient encore les anciens chemins à l'exécution ; deux liens de transition les
gardaient vivantes. Mesure de Jarvis du 28/11 sur `worktrees/moteur-cerveau` : sans le lien `_orientai-ref`, 5 tests
sur 69 de quatre fichiers passaient en « skipped » sans rien dire. Les chemins se lisent donc ici, et seulement ici.

Surcharges, lues à l'import :
- `CLAIRIERE_REF` : racine des références (mesures, bancs, bases datées) ; défaut `~/projets/clairiere/ref`.
- `CLAIRIERE_SITE` : dépôt du site ; défaut `~/projets/clairiere/site`.

Les docstrings et les scripts datés (`audit_empirique_2026-06-09/`, mesures sous `docs/`) citent encore les anciens
noms : c'est de l'historique, pas une lecture.
"""
from __future__ import annotations

import os
from pathlib import Path

RACINE_CLAIRIERE = Path.home() / "projets/clairiere"
REF = Path(os.environ.get("CLAIRIERE_REF") or RACINE_CLAIRIERE / "ref")
SITE = Path(os.environ.get("CLAIRIERE_SITE") or RACINE_CLAIRIERE / "site")


def ref(*parties: str) -> Path:
    """Un chemin sous la racine des références : `ref("verticale-2026-09", "battery_verticale.json")`."""
    return REF.joinpath(*parties)
