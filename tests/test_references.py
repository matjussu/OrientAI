"""Garde des références hors dépôt (ordre 2026-11-28-2047) : `tests/references.py` et `src/chemins.py`.

1. Une référence absente fait échouer le test en local, se saute en CI GitHub et s'y compte. Joué dans un pytest fils,
   sur une racine vide (`CLAIRIERE_REF`), pour que le résultat lu soit celui que verrait un vrai run.
   Levier (règle 9) : `ORIENTIA_SABOTAGE_REFERENCES=muet`, hérité par le fils, remet le saut silencieux : les tests 1
   rougissent.
2. Aucune chaîne du code exécuté (`src`, `tests`, `scripts/prod`, `scripts/comptes`) ne nomme un ancien dossier
   d'avant le rangement du 28/11. Lecture par l'AST : les docstrings et les commentaires, qui citent l'historique, ne
   comptent pas. Témoin positif : rejoué le 28/11 sur l'export de `a761a959` (main d'avant ce lot), il rend les 8
   lectures relevées par Jarvis (rapport de la PR).
"""
from __future__ import annotations

import ast
import os
import subprocess
import sys
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[1]
ANCIENS = ("_orientai-ref", ".orientia-bases-ref", "projets/OrientAI_Platform", "projets/OrientIA")
PERIMETRE = ("src", "tests", "scripts/prod", "scripts/comptes")

FILS = '''
from pathlib import Path
from src.chemins import ref
from tests.references import reference

@reference(ref("fichier-qui-n-existe-pas.json"))
def test_lit_une_reference():
    assert Path(ref("fichier-qui-n-existe-pas.json")).read_text()
'''


def _jouer_fils(tmp_path: Path, **env) -> subprocess.CompletedProcess:
    (tmp_path / "test_fils.py").write_text(FILS, encoding="utf-8")
    vide = tmp_path / "ref-vide"
    vide.mkdir()
    environ = {k: v for k, v in os.environ.items() if k not in ("GITHUB_ACTIONS", "ORIENTIA_REFERENCES",
                                                                "PYTEST_CURRENT_TEST", "PYTEST_ADDOPTS")}
    environ.update(CLAIRIERE_REF=str(vide), PYTHONPATH=str(RACINE), **env)
    # Le fils charge `tests/conftest.py` comme greffon : le mécanisme est celui de la vraie suite.
    return subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-c", str(RACINE / "pyproject.toml"),
         "-p", "tests.conftest", str(tmp_path / "test_fils.py")],
        cwd=RACINE, env=environ, capture_output=True, text=True, timeout=300)


def test_reference_absente_echoue_en_local(tmp_path):
    r = _jouer_fils(tmp_path)
    assert r.returncode == 1, r.stdout[-2000:]
    assert "1 error" in r.stdout and "référence hors dépôt absente" in r.stdout, r.stdout[-2000:]  # échec à la mise en place
    assert "références hors dépôt : 1 tests en dépendent, 0 sautés" in r.stdout, r.stdout[-2000:]


def test_reference_absente_sautee_et_comptee_en_ci(tmp_path):
    r = _jouer_fils(tmp_path, GITHUB_ACTIONS="true")
    assert r.returncode == 0, r.stdout[-2000:]
    assert "1 skipped" in r.stdout, r.stdout[-2000:]
    assert "références hors dépôt : 1 tests en dépendent, 1 sautés" in r.stdout, r.stdout[-2000:]
    assert "fichier-qui-n-existe-pas.json" in r.stdout, r.stdout[-2000:]


def test_adhesion_locale_sautee_et_comptee(tmp_path):
    r = _jouer_fils(tmp_path, ORIENTIA_REFERENCES="facultatives")
    assert r.returncode == 0 and "1 sautés" in r.stdout, r.stdout[-2000:]


def _docstrings(arbre: ast.AST) -> set[int]:
    ids = set()
    for n in ast.walk(arbre):
        corps = getattr(n, "body", None)
        if isinstance(corps, list):
            for x in corps:
                if isinstance(x, ast.Expr) and isinstance(x.value, ast.Constant) and isinstance(x.value.value, str):
                    ids.add(id(x.value))
    return ids


def lectures_anciennes(racine: Path) -> list[str]:
    """Les chaînes de code (hors docstrings et chaînes nues) qui nomment un ancien dossier, `fichier:ligne`."""
    trouvees = []
    for dossier in PERIMETRE:
        for f in sorted((racine / dossier).rglob("*.py")):
            if "__pycache__" in f.parts or f.name == "test_references.py":
                continue
            arbre = ast.parse(f.read_text(encoding="utf-8"), filename=str(f))
            exclues = _docstrings(arbre)
            for n in ast.walk(arbre):
                if (isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in exclues
                        and any(a in n.value for a in ANCIENS)):
                    trouvees.append(f"{f.relative_to(racine)}:{n.lineno}")
    return trouvees


def test_aucune_lecture_d_un_ancien_dossier():
    trouvees = lectures_anciennes(RACINE)
    if os.environ.get("ORIENTIA_SABOTAGE_REFERENCES") == "muet":
        pytest.skip("levier posé : ce test garde le code, pas le mécanisme")
    assert trouvees == [], trouvees


def test_le_balayage_voit_une_lecture(tmp_path):
    """Contrôle positif dans le même run : une lecture d'ancien chemin posée dans un faux dépôt est trouvée."""
    (tmp_path / "src").mkdir()
    (tmp_path / "src/m.py").write_text('"""Cite `_orientai-ref/x` : historique."""\n'
                                       'from pathlib import Path\nB = Path.home() / "projets/_orientai-ref/x"\n',
                                       encoding="utf-8")
    assert lectures_anciennes(tmp_path) == ["src/m.py:3"]
