"""Contrôleur générique d'un lot de couverture (lot L0, ordre 2026-10-27-0900) : une ligne de controles_lots.csv et trois
listes suffisent à contrôler un domaine. Témoin hors éco : un lot fictif « informatique » dont les listes sont tirées de la
base elle-même (vert), puis privées d'une fiche (rouge sur PERIMETRE et RECOUVREMENT). Les leviers éco restent joués par
tests/test_eco_gestion_lot1.py, qui passe par ce contrôleur."""
from __future__ import annotations

import csv
import os
import sqlite3
from pathlib import Path

import pytest

from src.collect import controles_domaine
from src.collect.controles_domaine import ControlesDomaine

RACINE = Path(__file__).resolve().parents[1]
BASE = Path(os.environ.get("METIERS_BASE", RACINE / "data/processed/base_etape_c.sqlite"))
pytestmark = pytest.mark.skipif(not BASE.exists(), reason="base de l'étape C non construite")


def _ecrire(chemin: Path, colonnes: list[str], lignes: list[tuple]) -> None:
    with chemin.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter=";", lineterminator="\n")
        w.writerow(colonnes)
        w.writerows(lignes)


def _lot(tmp_path: Path, con: sqlite3.Connection, retirer: int = 0) -> ControlesDomaine:
    ids = [r[0] for r in con.execute("SELECT id FROM formation WHERE domaine = 'informatique' ORDER BY id")]
    assert ids, "aucune fiche d'informatique : le témoin porterait sur zéro fiche"
    garde = ids[retirer:]
    _ecrire(tmp_path / "perimetre.csv", ["id"], [(i,) for i in garde])
    _ecrire(tmp_path / "avant.csv", ["id", "domaine"], [(i, "informatique") for i in garde]
            + [(ids[0], "cyber")] * bool(retirer))
    _ecrire(tmp_path / "changements.csv", ["id", "avant", "apres"], [])
    return ControlesDomaine("INFO", "informatique", "info", "perimetre.csv", "avant.csv", "changements.csv",
                            references=tmp_path)


def test_lot_fictif_vert_puis_rouge(tmp_path):
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        vert = _lot(tmp_path, con).controler(con)
        assert "T-INFO-PERIMETRE" not in vert and "T-INFO-RECOUVREMENT" not in vert, vert
        rouge = _lot(tmp_path, con, retirer=1).controler(con)
    assert "T-INFO-PERIMETRE" in rouge and "hors de la liste attendue" in rouge["T-INFO-PERIMETRE"][0][1]
    assert "T-INFO-RECOUVREMENT" in rouge


def test_liste_vide_refusee(tmp_path):
    _ecrire(tmp_path / "vide.csv", ["id"], [])
    lot = ControlesDomaine("X", "informatique", "info", "vide.csv", "vide.csv", "vide.csv", references=tmp_path)
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con, pytest.raises(ValueError, match="zéro"):
        lot.controler(con)


def test_registre_des_lots():
    lots = controles_domaine.lots()
    assert [l.code for l in lots] == ["ECO", "BTS", "MM", "L3", "L4"]
    for l in lots:
        for nom in (*l.perimetre.split("+"), l.avant, l.changements):
            assert (controles_domaine.REFERENCES / nom).exists(), nom
