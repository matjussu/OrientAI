"""Années ouvertes (src/collect/graphe_annees_ouvertes.py), hors ligne, sur des données fabriquées.

Garanties (conception V2, section 5) et leur falsification (règle 9) : un nœud d'années ouvertes ne porte que des
inscrits ; il en porte au moins un ; un lien part d'une fiche dont Paysage et mention sont ceux du nœud. Chaque levier
ORIENTIA_SABOTAGE_ANNEES doit faire rougir T-ANNEES.
"""
from __future__ import annotations

import sqlite3

import pytest

from src.collect import graphe_annees_ouvertes as ga
from src.collect.graphe_debouches import Graphe


class Constructeur:
    def __init__(self):
        self.g = Graphe()

    def version(self, regle):
        return "test"


def _sise(paysage, intitule, typ, niveau, effectif, diplom):
    return {"etablissement_id_paysage": paysage, "libelle_intitule_1": intitule, "typ_diplome_lib": typ,
            "niveau_lib": niveau, "effectif": str(effectif), "diplom": diplom, "etablissement_lib": "Université X"}


SISE = [
    _sise("PAY1", "Économie et gestion", "Licence LMD", "2ème année", 400, "2500001"),
    _sise("PAY1", "Économie et gestion", "Licence LMD", "3ème année", 300, "2500001"),
    _sise("PAY1", "Économie et gestion", "Licence LMD", "3ème année", 20, "2500002"),   # 2e code, additionné
    _sise("PAY1", "Économie", "Licence LMD", "2ème année", 50, "2500003"),                # mention voisine, préfixe
    _sise("PAY1", "Physique", "Master LMD", "2ème année", 80, "4500001"),
    _sise("PAY2", "Économie et gestion", "Licence LMD", "2ème année", 999, "2500009"),     # autre établissement
]
FORMATIONS = [
    {"id": "psup:1", "type": "licence", "espace": "psup"},
    {"id": "psup:2", "type": "licence", "espace": "psup"},      # même établissement, mention sans ligne SISE
    {"id": "mm:1", "type": "master", "espace": "mm"},
]


def _graphe(monkeypatch, levier=None):
    if levier:
        monkeypatch.setenv("ORIENTIA_SABOTAGE_ANNEES", levier)
    else:
        monkeypatch.delenv("ORIENTIA_SABOTAGE_ANNEES", raising=False)
    c = Constructeur()
    for fid, mention, pay in (("psup:1", "dn:licence:ECONOMIE ET GESTION", "PAY1"), ("psup:2", "dn:licence:ECONOMIE APPLIQUEE", "PAY1"),
                              ("mm:1", "dn:master:PHYSIQUE", "PAY1")):
        c.g.ajouter_identifiant(fid, "paysage", pay)
        c.g.ajouter_lien(fid, mention, "r", "v")
    a = ga.AnneesOuvertes(c, FORMATIONS, SISE, poser=True)
    a.construire()
    return c.g, a


def _base(g) -> sqlite3.Connection:
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE noeud (noeud_id, type_noeud, libelle, type_formation, formation_id, cree_par_regle, attributs_json)")
    con.execute("CREATE TABLE fait (portee, indicateur)")
    con.execute("CREATE TABLE lien (de, vers, nature, regle_id)")
    con.execute("CREATE TABLE identifiant (noeud_id, systeme, valeur)")
    con.executemany("INSERT INTO noeud VALUES (?,?,?,?,?,?,?)", [tuple(n[k] for k in ("noeud_id", "type_noeud", "libelle",
                    "type_formation", "formation_id", "cree_par_regle", "attributs_json")) for n in g.noeud.values()])
    con.executemany("INSERT INTO fait VALUES (?,?)", [(f["portee"], f["indicateur"]) for f in g.fait.values()])
    con.executemany("INSERT INTO lien VALUES (?,?,?,?)", [(l["de"], l["vers"], l["nature"], l["regle_id"])
                                                          for l in g.lien.values()])
    con.executemany("INSERT INTO identifiant VALUES (?,?,?)", [(i["noeud_id"], i["systeme"], i["valeur"])
                                                               for i in g.identifiant.values()])
    return con


def test_annees_servies_par_cle_exacte(monkeypatch):
    g, a = _graphe(monkeypatch)
    lic = ga.noeud_id("PAY1", "licence", "ECONOMIE ET GESTION")
    faits = {(f["portee"], f["indicateur"]): f for f in g.fait.values()}
    assert faits[(lic, "inscrits_l2")]["valeur_num"] == 400
    assert faits[(lic, "inscrits_l3")]["valeur_num"] == 320 and faits[(lic, "inscrits_l3")]["denombre_par_nous"] == 1
    assert faits[(ga.noeud_id("PAY1", "master", "PHYSIQUE"), "inscrits_m2")]["valeur_num"] == 80
    assert ("psup:1", lic, "releve_de") in g.lien
    assert not any(l["de"] == "psup:2" and l["regle_id"] == ga.REGLE for l in g.lien.values())   # aucune ligne SISE
    assert all(f["indicateur"] in ga.INDICATEURS for f in g.fait.values())


def test_controle_vert_sans_sabotage(monkeypatch):
    g, _ = _graphe(monkeypatch)
    assert ga.controler(_base(g)) == {}


@pytest.mark.parametrize("levier", ga.SABOTAGES)
def test_falsification(levier, monkeypatch):
    g, _ = _graphe(monkeypatch, levier)
    assert ga.controler(_base(g)).get("T-ANNEES"), levier


def test_par_defaut_rien_n_est_pose_mais_les_cles_ancrees_sont_connues(monkeypatch):
    """Décision de Matteo du 16/11 (15573) : aucun inscrit sur les fiches existantes ; les clés ancrées restent connues."""
    monkeypatch.delenv("ORIENTIA_SABOTAGE_ANNEES", raising=False)
    c = Constructeur()
    for fid, mention, pay in (("psup:1", "dn:licence:ECONOMIE ET GESTION", "PAY1"), ("mm:1", "dn:master:PHYSIQUE", "PAY1")):
        c.g.ajouter_identifiant(fid, "paysage", pay)
        c.g.ajouter_lien(fid, mention, "r", "v")
    a = ga.AnneesOuvertes(c, FORMATIONS, SISE)
    a.construire()
    assert not c.g.fait and not any(n.startswith("an:") for n in c.g.noeud)
    assert ("PAY1", "licence", "ECONOMIE ET GESTION") in a.servies and ("PAY1", "master", "PHYSIQUE") in a.servies
