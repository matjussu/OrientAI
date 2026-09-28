"""La suite est hors ligne par défaut (ordre 2026-09-28-1525, lot 1) : la collecte ne charge aucun secret.

Falsification : `ORIENTIA_SABOTAGE_HORS_LIGNE=collecte_charge_env` fait appeler `index_available()` à la collecte par
`test_golden_ci.py` (l'ancien défaut) ; ce test doit alors rougir si `.env` porte des clés. Le contrôle réseau, lui, se
fait en coupant le réseau (`unshare -rn`) : voir `docs/prod/mesures/lot1_tests_hors_ligne.md`.
"""
from __future__ import annotations

import os
import re

import pytest

from tests.conftest import ENV_AU_DEMARRAGE, reseau_autorise

SECRET = re.compile(r"(KEY|TOKEN|SECRET|PASSWORD)", re.IGNORECASE)


@pytest.mark.skipif(reseau_autorise(), reason="adhésion au réseau : charger .env est alors voulu")
def test_la_collecte_ne_charge_aucun_secret():
    apparues = sorted(n for n in set(os.environ) - ENV_AU_DEMARRAGE if SECRET.search(n))
    assert not apparues, f"variables secrètes chargées pendant la collecte : {apparues}"
