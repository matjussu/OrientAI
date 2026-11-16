"""Poursuites d'études Onisep (src/collect/graphe_poursuites_onisep.py), hors ligne, sur des données fabriquées.

Garanties (conception CONCEPTION-V2-poursuites-onisep.md, section 4) et leur falsification (règle 9) : un lien de
poursuite relie deux diplômes nationaux par leurs identifiants Onisep, ou une licence pro par l'égalité exacte de sa
mention ; tout lien vient du brut. Chaque levier ORIENTIA_SABOTAGE_ONISEP doit faire rougir T-ONISEP-POURSUITE.
"""
from __future__ import annotations

import sqlite3

import pytest

from src.collect import graphe_poursuites_onisep as gp
from src.collect.graphe_debouches import Graphe


class Constructeur:
    def __init__(self):
        self.g = Graphe()
        for noeud, for_ in (("dn:bts:COMPTABILITE ET GESTION", "FOR.1"), ("dn:bts:SIO", "FOR.2"),
                            ("dn:licence:DROIT", "FOR.3"), ("dn:master:DROIT", "FOR.4")):
            self.g.ajouter_noeud(noeud, "diplome_national", noeud, "r")
            self.g.ajouter_identifiant(noeud, "onisep_for", for_, "onisep_ideo_fiches_metiers")

    def version(self, regle):
        return "test"


FORMATIONS = [
    {"id": "univ:s1", "espace": "univ", "type_libelle": "Licence professionnelle",
     "filiere": "Métiers de la gestion et de la comptabilité : comptabilité et paie"},
    {"id": "univ:s2", "espace": "univ", "type_libelle": "Licence professionnelle",
     "filiere": "Métiers de la gestion et de la comptabilité : contrôle de gestion"},
    {"id": "psup:1", "espace": "psup", "type_libelle": "BTS", "filiere": "x"},
]
BRUT = [
    ("FOR.1", "BTS CG", "FOR.10", "licence pro mention métiers de la gestion et de la comptabilité : comptabilité et paie"),
    ("FOR.1", "BTS CG", "FOR.11", "licence pro mention métiers de la gestion et de la comptabilité : fiscalité"),  # absente
    ("FOR.3", "licence droit", "FOR.4", "master mention droit"),
    ("FOR.9", "inconnu", "FOR.4", "master mention droit"),                                   # départ hors base
]


def _construire(monkeypatch, levier=None):
    if levier:
        monkeypatch.setenv("ORIENTIA_SABOTAGE_ONISEP", levier)
    else:
        monkeypatch.delenv("ORIENTIA_SABOTAGE_ONISEP", raising=False)
    c = Constructeur()
    p = gp.PoursuitesOnisep(c, FORMATIONS, BRUT)
    p.construire()
    return c.g, p


def _base(g) -> sqlite3.Connection:
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE lien (de, vers, nature, regle_id, preuve, source_id)")
    con.execute("CREATE TABLE identifiant (noeud_id, systeme, valeur)")
    con.execute("CREATE TABLE formation (id, filiere)")
    con.executemany("INSERT INTO lien VALUES (?,?,?,?,?,?)", [(l["de"], l["vers"], l["nature"], l["regle_id"], l["preuve"],
                                                               l["source_id"]) for l in g.lien.values()])
    con.executemany("INSERT INTO identifiant VALUES (?,?,?)", [(i["noeud_id"], i["systeme"], i["valeur"])
                                                               for i in g.identifiant.values()])
    con.executemany("INSERT INTO formation VALUES (?,?)", [(f["id"], f["filiere"]) for f in FORMATIONS])
    return con


def test_liens_et_rien_d_autre(monkeypatch):
    g, p = _construire(monkeypatch)
    liens = {(l["de"], l["vers"]) for l in g.lien.values() if l["nature"] == gp.NATURE}
    lp = "dn:lp:METIERS DE LA GESTION ET DE LA COMPTABILITE COMPTABILITE ET PAIE"
    assert liens == {("dn:bts:COMPTABILITE ET GESTION", lp), ("dn:licence:DROIT", "dn:master:DROIT")}
    assert ("univ:s1", lp, "releve_de") in g.lien and ("univ:s2", lp, "releve_de") not in g.lien
    assert all(l["source_id"] == gp.SOURCE and l["statut"] == "exact_code" for l in g.lien.values()
               if l["nature"] == gp.NATURE)
    assert p.comptes["hors base (départ ou arrivée)"] == 2


def test_controle_vert(monkeypatch):
    g, _ = _construire(monkeypatch)
    assert gp.controler(_base(g), BRUT) == {}


@pytest.mark.parametrize("levier", gp.SABOTAGES)
def test_falsification(levier, monkeypatch):
    g, _ = _construire(monkeypatch, levier)
    assert gp.controler(_base(g), BRUT).get("T-ONISEP-POURSUITE"), levier


def test_brut_change_rougit():
    """Un lien dont le libellé n'est plus celui du brut (brut relu autrement) est refusé."""
    g = Constructeur().g
    g.ajouter_lien("dn:licence:DROIT", "dn:master:DROIT", gp.REGLE, "v", nature=gp.NATURE,
                   preuve="FOR.3 -> FOR.4 : master mention droit des affaires")
    g.lien[("dn:licence:DROIT", "dn:master:DROIT", gp.NATURE)]["source_id"] = gp.SOURCE
    assert gp.controler(_base(g), BRUT).get("T-ONISEP-POURSUITE")


def test_mention_lp():
    assert gp.mention_lp("licence pro mention métiers du livre : édition") == "METIERS DU LIVRE EDITION"
    assert gp.mention_lp("master mention droit") is None
