"""Gate CI golden 50q (Phase 4, order 0825) — non-régression retrieval.

Test d'INTÉGRATION : nécessite l'index FAISS (gitignored) + MISTRAL_API_KEY, et
appelle l'API Mistral (payant). Ignoré par défaut depuis le 28/09 (tests hors ligne,
`tests/conftest.py`) : `ORIENTIA_TESTS_RESEAU=1` pour le lancer. Sans adhésion,
`index_available()` n'est PAS appelé, parce qu'il charge tout `.env` dans l'environnement
(`src/eval/golden_ci.py:_load_env`) et qu'il le faisait dès la collecte. Lancer le gate complet :
    PYTHONPATH=. .venv/bin/python -m src.eval.golden_ci
ou via le script qui ajoute la passe juge non bloquante :
    bash audit_empirique_2026-06-09/golden_ci.sh
"""
from __future__ import annotations

import os

import pytest

from src.eval.golden_ci import RECALL_SOURCE_FLOOR, index_available, run_recall_gate
from tests.conftest import reseau_autorise

pytestmark = pytest.mark.golden

# Levier de falsification (règle 9) : rejoue l'ancien défaut, `index_available()` appelé à la collecte sans adhésion.
# `tests/test_hors_ligne.py` doit alors rougir.
if os.environ.get("ORIENTIA_SABOTAGE_HORS_LIGNE") == "collecte_charge_env":
    index_available()


@pytest.mark.skipif(not reseau_autorise() or not index_available(),
                    reason="appel réel à Mistral : ORIENTIA_TESTS_RESEAU=1, index FAISS et MISTRAL_API_KEY requis")
def test_golden_retrieval_source_recall_non_regressed():
    """Le top-k retrieval doit surfacer une fiche de la source attendue
    (parcoursup/monmaster) pour les questions golden qui en spécifient une.
    Signal propre (≠ recall domain, ambigu et non gaté)."""
    m = run_recall_gate()
    assert m["recall_source"] is not None, "aucune question avec expected_source"
    assert m["recall_source"] >= RECALL_SOURCE_FLOOR, (
        f"recall source régressé : {m['recall_source_n']} "
        f"({m['recall_source']:.1%}) < plancher {RECALL_SOURCE_FLOOR:.0%}. "
        f"Misses : {[x for x in m['misses'] if x['type'] == 'source']}"
    )
