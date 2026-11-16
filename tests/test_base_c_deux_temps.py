"""Construction de la base C en deux processus (ordre 2026-11-16-1340) : les refus du contrôleur.

Aucune vraie base n'est chargée : les deux refus ont lieu avant le premier contrôle, sur une base jetable qui ne
porte que la table `meta`. Le témoin que les contrôles joués dans un autre processus rendent la même chose que dans
le processus de la construction est une mesure sur la vraie base (docs/catalogue/processus-a-part/MESURE.md).
"""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from src.collect import base_etape_c as bc


def _jetable(dossier: Path, meta: dict) -> Path:
    p = dossier / "base_etape_c.sqlite.a_controler"
    with sqlite3.connect(p) as con:
        con.execute("CREATE TABLE meta (cle TEXT PRIMARY KEY, valeur TEXT)")
        con.executemany("INSERT INTO meta VALUES (?, ?)", [(k, json.dumps(v)) for k, v in meta.items()])
    con.close()
    return p


def _controler(p: Path) -> int:
    base = p.with_name("base_etape_c.sqlite")
    return bc.controler_et_promouvoir(p, base, p.with_name("m.json"), None, p.parent, "",
                                      ecrire_reference_derive=False, sans_copie_resultats=True)


def _sans_leviers(monkeypatch):
    for k in [k for k in __import__("os").environ if k.startswith("ORIENTIA_SABOTAGE_")]:
        monkeypatch.delenv(k)


def test_leviers_lus_sont_les_seuls_orientia_sabotage_non_vides(monkeypatch):
    _sans_leviers(monkeypatch)
    monkeypatch.setenv("ORIENTIA_SABOTAGE_SOCLE", "derive")
    monkeypatch.setenv("ORIENTIA_SABOTAGE_C", "")
    monkeypatch.setenv("ORIENTIA_AUTRE", "x")
    assert bc.leviers_sabotage() == {"ORIENTIA_SABOTAGE_SOCLE": "derive"}


def test_fichier_sans_etat_de_construction_refuse_sans_controle(tmp_path, monkeypatch):
    _sans_leviers(monkeypatch)
    p = _jetable(tmp_path, {"commande": "python -m src.collect.base_etape_c"})
    assert _controler(p) == 2
    assert p.exists() and not (tmp_path / "base_etape_c.sqlite").exists()


def test_leviers_differents_de_la_construction_refuse_sans_controle(tmp_path, monkeypatch):
    """Construite sans levier, contrôlée avec un levier (ou l'inverse) : la base n'est ni contrôlée ni promue."""
    _sans_leviers(monkeypatch)
    p = _jetable(tmp_path, {bc.CLE_ETAT: {"fautes_lot": {}, "alarmes": [], "sabotages": {}}})
    monkeypatch.setenv("ORIENTIA_SABOTAGE_SOCLE", "derive")
    assert _controler(p) == 2
    assert p.exists() and not (tmp_path / "base_etape_c.sqlite").exists()
    with sqlite3.connect(p) as con:   # l'état reste : le contrôle peut être rejoué avec les bons leviers
        assert con.execute("SELECT count(*) FROM meta WHERE cle = ?", (bc.CLE_ETAT,)).fetchone() == (1,)
    con.close()
