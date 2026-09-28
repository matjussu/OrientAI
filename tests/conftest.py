"""Tests hors ligne par défaut (ordre 2026-09-28-1525, lot 1).

Un test qui appelle le réseau (API Mistral, CLI `claude`) ne tourne que sur adhésion explicite :
`ORIENTIA_TESTS_RESEAU=1`. Sans elle, `pytest tests/` n'appelle rien de payant et ne lit pas `.env`.

Mesure qui a motivé le changement (inventaire du 28/09, docs/prod/mesures/inventaire_menage_2026-09-28.md, section 5) :
sans variable, 8 tests de `test_judge_faithfulness.py` appelaient Haiku, et `test_golden_ci.py` chargeait tout `.env`
dès la collecte puis appelait l'API Mistral, hors de portée de `OFFLINE_JUDGE_TESTS`.

`ENV_AU_DEMARRAGE` : les noms de variables présents avant la collecte, relus par `test_hors_ligne.py` pour prouver que la
collecte n'a chargé aucun secret.
"""
from __future__ import annotations

import os

ENV_AU_DEMARRAGE = frozenset(os.environ)


def reseau_autorise() -> bool:
    """Adhésion explicite aux tests qui appellent le réseau. `OFFLINE_JUDGE_TESTS=1` (CI) l'emporte toujours."""
    return os.environ.get("ORIENTIA_TESTS_RESEAU") == "1" and os.environ.get("OFFLINE_JUDGE_TESTS") != "1"
