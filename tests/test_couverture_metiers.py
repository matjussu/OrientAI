"""Garde de couverture du chemin licence vers master vers métier (contrat Métiers v0.5, section 15).

`docs/metiers/mesures/couverture.py --verifier` sort en erreur sur toute baisse non annoncée. Témoin positif : sur une
copie jetable de la base, un lien métier passé en `rejete` fait rougir la garde ; témoin négatif : la base inchangée
passe. Sans la base (CI), le test saute avec sa raison : non joué, jamais vert.
"""
from __future__ import annotations

import os
import shutil
import sqlite3
import subprocess
import sys
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[1]
BASE = Path(os.environ.get("METIERS_BASE", RACINE / "data/processed/base_etape_c.sqlite"))
SCRIPT = RACINE / "docs/metiers/mesures/couverture.py"
pytestmark = pytest.mark.skipif(not BASE.exists(), reason="base métiers absente (METIERS_BASE)")


def _garde(base: Path) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(SCRIPT), "--verifier", "--base", str(base)], capture_output=True,
                          text=True, cwd=RACINE, timeout=600)


def test_garde_verte_sur_la_base_de_reference():
    r = _garde(BASE)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "garde couverture : verte" in r.stdout


def test_garde_rouge_si_un_lien_metier_tombe(tmp_path):
    copie = tmp_path / "base.sqlite"
    shutil.copyfile(BASE, copie)
    with sqlite3.connect(copie) as con:
        n = con.execute("UPDATE lien SET statut = 'rejete' WHERE nature = 'accessible_avec' AND "
                        "de = 'dn:master:ACTUARIAT' AND vers = 'met:MET.861'").rowcount
    assert n == 1
    r = _garde(copie)
    assert r.returncode == 1 and "BAISSE NON ANNONCÉE : par_master_branche|Actuariat|metiers_directs|3->2" in r.stdout
