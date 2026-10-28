"""Liste de relecture générique d'un lot (lot L0, ordre 2026-10-27-0900, src/eval/couverture/relecture.py).

Témoin d'équivalence, hors de ce fichier (docs/couverture/l0/RAPPORT-L0.md) : sur la base v2p, la spécification éco
(docs/couverture/l0/spec_relecture_eco.json) rend les quatre CSV de relecture_lot1.py à l'octet et les mêmes 181 lignes de
métiers et d'arbitrages. Ici : la section neuve (affichages encore proposés) et la réserve tirée de la note."""
from __future__ import annotations

import os
import shutil
import sqlite3
from pathlib import Path

import pytest

from src.eval.couverture import relecture

RACINE = Path(__file__).resolve().parents[1]
BASE = Path(os.environ.get("METIERS_BASE", RACINE / "data/processed/base_etape_c.sqlite"))
SPEC = {"domaine": "eco_gestion"}


def test_reserve_tiree_de_la_note():
    note = "« Mentions - Cinéma » absente de la liste nationale des mentions (Légifrance), présente dans InserSup"
    assert relecture.reserve_mention({"mention_1": "Cinéma", "mention_2": "Gestion", "note": note}) == \
        " (Cinéma absente de la liste nationale, présente dans InserSup)"
    assert relecture.reserve_mention({"mention_1": "Droit", "mention_2": "", "note": "rien"}) == ""


@pytest.mark.skipif(not BASE.exists(), reason="base de l'étape C non construite")
def test_affichage_propose_atteint_par_le_domaine(tmp_path, monkeypatch):
    """La ligne de la discipline 31 (masters MBFA, validée en 13393) n'est pas listée ; repassée en « propose », elle
    l'est, avec ses fiches. (Sur la base du lot L1, d'autres lignes proposées sont atteintes par les BTS d'éco : c'est la
    relecture du lot, pas une faute.)"""
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        b = relecture.Base(con)
        avant = relecture.affichages_proposes(b, SPEC)
        assert not any(x["poste"].startswith("SISE disc 31") for x in avant)
        shutil.copytree(relecture.REFS, tmp_path / "domaines")
        f = tmp_path / "domaines/affiche_comme.csv"
        lignes = f.read_text(encoding="utf-8").split("\n")
        k = next(n for n, l in enumerate(lignes) if l.startswith("sise;disc;31;"))
        lignes[k] = lignes[k].replace(";valide;", ";propose;", 1)
        f.write_text("\n".join(lignes), encoding="utf-8")
        monkeypatch.setattr(relecture, "REFS", tmp_path / "domaines")
        rouge = relecture.affichages_proposes(b, SPEC)
    assert rouge and rouge[0]["poste"].startswith("SISE disc 31") and rouge[0]["fiches_du_domaine"] > 0
