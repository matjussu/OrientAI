"""Tests qui lisent une référence hors dépôt (`src/chemins.py`) : une référence absente ne se tait plus (ordre 2026-11-28-2047).

Mesure qui l'a imposé (Jarvis, 28/11, `worktrees/moteur-cerveau`) : sans le lien de transition `~/projets/_orientai-ref`,
`tests/test_concordance.py`, `test_controles_v3b.py`, `test_ecoles_v3b.py` et `test_pages_publiques.py` donnaient
64 passés et 5 « skipped », sans un mot ; avec le lien, 69 passés. Un `skipif(not chemin.exists())` ne distingue pas
« la CI n'a pas ces fichiers » de « le chemin est faux ».

Règle :
- **en local**, une référence absente fait ÉCHOUER le test, avec le chemin attendu et la racine (`CLAIRIERE_REF`) ;
- **en CI GitHub** (`GITHUB_ACTIONS=true`, posée par le runner), qui n'a pas ces fichiers, le test est sauté, et le saut
  est compté dans le résumé de fin de run ;
- `ORIENTIA_REFERENCES=facultatives` : adhésion explicite au saut en local (une machine sans `clairiere/ref`), comptée
  de la même façon.

Le résumé de fin (`tests/conftest.py`, `pytest_terminal_summary`) imprime toujours une ligne, même à zéro saut : le nombre
de tests qui demandent une référence est le compte de couverture du mécanisme, à côté de son témoin.

Deux formes :
- `@reference(chemin, ...)` sur un test (ou `pytestmark = reference(...)`) : vérifié avant le test ;
- `exiger(chemin, ...)` dans le corps d'un test, quand le chemin n'est connu qu'à l'exécution.

Levier de falsification (règle 9), jamais posé ailleurs : `ORIENTIA_SABOTAGE_REFERENCES=muet` remet l'ancien comportement
(saut silencieux, rien compté) ; `tests/test_references.py` doit alors rougir.
"""
from __future__ import annotations

import os
from pathlib import Path

import pytest

from src.chemins import REF

reference = pytest.mark.reference

MARQUES: set[str] = set()
SAUTES: list[tuple[str, list[str]]] = []


def facultatives() -> bool:
    """Le saut est permis : runner GitHub, ou adhésion explicite en local."""
    return os.environ.get("GITHUB_ACTIONS") == "true" or os.environ.get("ORIENTIA_REFERENCES") == "facultatives"


def _sabotage() -> bool:
    return os.environ.get("ORIENTIA_SABOTAGE_REFERENCES") == "muet"


def verifier(nodeid: str, chemins) -> None:
    """Rien si toutes les références existent ; sinon saut compté (CI, adhésion) ou échec (local)."""
    MARQUES.add(nodeid)
    manquants = [str(p) for p in chemins if not Path(p).exists()]
    if not manquants:
        return
    if _sabotage():
        pytest.skip("référence absente")
    if facultatives():
        SAUTES.append((nodeid, manquants))
        pytest.skip(f"référence hors dépôt absente : {', '.join(manquants)}")
    pytest.fail(
        f"référence hors dépôt absente : {', '.join(manquants)}\n"
        f"racine des références : {REF} (surcharge : CLAIRIERE_REF, src/chemins.py).\n"
        "En local, un test qui dépend d'une référence ne se saute pas : un chemin faux s'y lirait comme une CI sans "
        "fichiers. Machine sans références : ORIENTIA_REFERENCES=facultatives (sauts comptés en fin de run).",
        pytrace=False,
    )


def exiger(*chemins) -> None:
    """Forme d'exécution de `@reference`, pour le test en cours."""
    verifier(os.environ.get("PYTEST_CURRENT_TEST", "?").rsplit(" ", 1)[0], chemins)


def resume() -> str:
    """La ligne de fin de run : compte des tests marqués et des sauts, toujours imprimée."""
    if _sabotage():
        return ""
    ligne = f"références hors dépôt : {len(MARQUES)} tests en dépendent, {len(SAUTES)} sautés ; racine {REF}"
    if SAUTES:
        ligne += "\n" + "\n".join(f"  sauté : {n} ({', '.join(m)})" for n, m in SAUTES)
    return ligne
