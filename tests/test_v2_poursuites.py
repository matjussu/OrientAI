"""Rendu des poursuites Onisep dans lire_fiche (src/v2/poursuites.py), hors ligne, sur une base en mémoire.

Garantie (conception CONCEPTION-V2-poursuites-onisep.md, 4.2) : la section attribue à l'Onisep, dit « au niveau national »
et « sans garantie d'admission », et ne vient que des liens exposés ; levier poursuites_sans_attribution (règle 9).
"""
from __future__ import annotations

import sqlite3

from src.v2 import poursuites as po

STATUTS, LICENCES = ("exact_code", "valide"), ("ouverte",)


def _con(licence="ouverte", statut="exact_code"):
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE lien (de, vers, nature, statut, preuve, source_id)")
    con.execute("CREATE TABLE noeud (noeud_id, libelle)")
    con.execute("CREATE TABLE source (source_id, licence_statut)")
    con.execute("CREATE TABLE formation (id)")
    con.executemany("INSERT INTO formation VALUES (?)", [("psup:1",), ("univ:s1",), ("univ:s2",)])
    con.executemany("INSERT INTO noeud VALUES (?,?)", [("dn:bts:CG", "BTS comptabilité et gestion"), ("dn:lp:X", "LP X")])
    con.execute("INSERT INTO source VALUES (?,?)", (po.SOURCE, licence))
    con.executemany("INSERT INTO lien VALUES (?,?,?,?,?,?)", [
        ("psup:1", "dn:bts:CG", "releve_de", "valide", None, None),
        ("univ:s1", "dn:lp:X", "releve_de", "exact_code", None, None),
        ("univ:s2", "dn:lp:X", "releve_de", "exact_code", None, None),
        ("dn:bts:CG", "dn:lp:X", po.NATURE, statut, "FOR.1 -> FOR.2 : licence pro mention x", po.SOURCE)])
    return con


def test_detail_attribue_et_compte(monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    ps = po.lire(_con(), "psup:1", STATUTS, LICENCES)
    assert ps == [{"depart": "BTS comptabilité et gestion", "vers": "dn:lp:X", "libelle": "licence pro mention x", "fiches": 2}]
    texte = "\n".join(po.rendre(ps, True, "S2"))
    assert "citées par l'Onisep" in texte and "au niveau national" in texte and "garantie d'admission" in texte
    assert "licence pro mention x (2 fiches en base)" in texte and "université" not in texte


def test_essentiel_une_ligne_de_compte(monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    lignes = po.rendre(po.lire(_con(), "psup:1", STATUTS, LICENCES), False, "S2")
    assert len(lignes) == 1 and ": 1 (" in lignes[0] and "detail=true" in lignes[0]


def test_rien_hors_exposition():
    assert po.lire(_con(licence="fermee"), "psup:1", STATUTS, LICENCES) == []
    assert po.lire(_con(statut="propose"), "psup:1", STATUTS, LICENCES) == []
    assert po.rendre([], True, "S1") == []


def test_falsification_sans_attribution(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "poursuites_sans_attribution")
    texte = "\n".join(po.rendre(po.lire(_con(), "psup:1", STATUTS, LICENCES), True, "S2"))
    assert not ("Onisep" in texte and "garantie d'admission" in texte)
