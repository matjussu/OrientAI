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

# B386 (docs/couverture/BACKLOG.md) : l'état du budget s'écrivait dans `data/etat/` du dépôt et s'y cumulait d'une passe à
# l'autre (mesuré le 12/11 dans un worktree : 44,05 USD fictifs, classes en pause, tours au mur, tests rouges sans rapport
# avec le code). Posé ici, au chargement, parce que `server._budget` lit son dossier à l'import. Une valeur déjà posée
# par l'appelant est respectée. Le dossier jetable est retiré à la fin du processus.
if not os.environ.get("ORIENTIA_ETAT_DIR"):
    import atexit
    import shutil
    import tempfile

    _ETAT_TESTS = tempfile.mkdtemp(prefix="orientia-etat-tests-")
    os.environ["ORIENTIA_ETAT_DIR"] = _ETAT_TESTS
    atexit.register(shutil.rmtree, _ETAT_TESTS, True)


# Garde de version (src/api/garde_version.py) : au démarrage du serveur, elle lirait le /health de prod. La suite reste
# hors ligne : éteinte ici, sauf valeur déjà posée par l'appelant ; ses tests appellent ses fonctions directement.
os.environ.setdefault("ORIENTIA_GARDE_VERSION", "off")


def reseau_autorise() -> bool:
    """Adhésion explicite aux tests qui appellent le réseau. `OFFLINE_JUDGE_TESTS=1` (CI) l'emporte toujours."""
    return os.environ.get("ORIENTIA_TESTS_RESEAU") == "1" and os.environ.get("OFFLINE_JUDGE_TESTS") != "1"


# B392 (garde disque) : refus de copier un gros fichier sous 10 Go disponibles, et gros fichiers du `tmp_path` effacés
# même en échec. Détail et mesure : `tests/garde_disque.py`.
from tests.garde_disque import _garde_disque_tmp_path, installer as _installer_garde_disque  # noqa: E402,F401

_installer_garde_disque()


# Références hors dépôt (ordre 2026-11-28-2047) : absente en local, le test échoue ; en CI, saut compté. Détail et mesure :
# `tests/references.py`.
from tests import references as _references  # noqa: E402


def pytest_configure(config):
    config.addinivalue_line("markers", "reference(*chemins): lit une référence hors dépôt (tests/references.py)")


def pytest_runtest_setup(item):
    for m in item.iter_markers("reference"):
        _references.verifier(item.nodeid, m.args)


def pytest_terminal_summary(terminalreporter):
    ligne = _references.resume()
    if ligne:
        terminalreporter.write_line(ligne)
