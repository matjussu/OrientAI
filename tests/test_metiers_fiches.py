"""`src/v2/metiers_fiches.json` (ordre 2026-10-07-1423, 5bis ; conditions de Jarvis du 07/10) : extrait par
`src/collect/metiers_fiches.py` des sources vérifiées de la base, jamais à la main.

Sans les sources brutes (`data/raw`, hors git) ni la base, les tests qui les lisent sautent ; ceux qui lisent le fichier
et le verrou tournent partout.
"""
from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path

import pytest

from src.collect import metiers_fiches as mf

RACINE = Path(__file__).resolve().parents[1]
FICHIER = json.loads(mf.SORTIE.read_text(encoding="utf-8"))
VERROU = json.loads((RACINE / "data/reference/sources_officielles.json").read_text(encoding="utf-8"))


def test_met861_actuaire_cite_7_formations():
    # Mesure du 07/10 sur l'export du 15/09/2026 (Jarvis : « MET.861 en cite 7 »).
    assert FICHIER["formations_min_requise"]["MET.861"] == 7


def test_provenance_est_celle_du_verrou_et_des_releves():
    p = FICHIER["provenance"]
    assert p["fiches_onisep"]["sha256"] == VERROU["onisep_ideo_fiches_metiers"]["sha256"]
    for cle, chemin in (("sha256", "chemin"), ("alias_sha256", "alias")):
        assert p["annexe_compat"][cle] == hashlib.sha256((RACINE / p["annexe_compat"][chemin]).read_bytes()).hexdigest()


def test_ecarts_voit_une_valeur_faussee():
    """Témoin du comparateur : une copie dont MET.861 vaut 8 est un écart, la copie exacte n'en est pas un."""
    faux = copy.deepcopy(FICHIER)
    faux["formations_min_requise"]["MET.861"] = 8
    assert mf.ecarts(FICHIER, copy.deepcopy(FICHIER)) == []
    assert mf.ecarts(faux, FICHIER) == ["formations_min_requise[MET.861] : 8 dans le fichier, 7 dans la source"]


@pytest.mark.skipif(not (RACINE / VERROU["onisep_ideo_fiches_metiers"]["chemin"]).exists(),
                    reason="export Onisep brut absent (data/raw, hors git)")
def test_fichier_a_jour_avec_les_sources():
    assert mf.ecarts(FICHIER, mf.construire()) == []


def _base():
    import os
    b = os.environ.get("METIERS_BASE")
    return Path(b) if b and Path(b).exists() else None


@pytest.mark.skipif(_base() is None, reason="base métiers non construite (METIERS_BASE)")
def test_tout_metier_et_tout_master_de_la_base_y_figurent():
    import sqlite3
    con = sqlite3.connect(f"file:{_base()}?mode=ro", uri=True)
    metiers = {m.split(":", 1)[1] for (m,) in con.execute("SELECT DISTINCT metier FROM metier_lu")}
    masters = {m for (m,) in con.execute("SELECT DISTINCT vers FROM lien_lu WHERE nature = 'compatible_reglementaire'")}
    assert metiers and not metiers - set(FICHIER["formations_min_requise"])
    assert masters and not masters - set(FICHIER["licences_compatibles"])
