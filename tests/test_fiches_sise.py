"""Fiches neuves nées de SISE (src/collect/graphe_fiches_sise.py), hors ligne, sur des données fabriquées.

Garanties (conception V2, section 7) et leur falsification : une fiche porte sa clé SISE ; son nœud d'inscrits ne porte
que des inscrits ; aucune L3 ne devient une fiche (relecture des doublons du 16/11) ; une M2 dont la mention sert
déjà un master de la base dans le même département ne devient pas une fiche (co-accréditation).
"""
from __future__ import annotations

import json
import sqlite3

import pytest

from src.collect import graphe_fiches_sise as gf
from src.collect import sites_universite as su
from src.collect.graphe_debouches import Graphe


class Constructeur:
    def __init__(self):
        self.g = Graphe()

    def version(self, regle):
        return "test"


class Inclusion:
    def domaine_master(self, secteur, mention=None):
        return "sise"


def _l(typ, niveau, intitule, diplom, effectif, sect="06", commune="37261"):
    return {"typ_diplome_lib": typ, "niveau_lib": niveau, "libelle_intitule_1": intitule, "libelle_intitule_2": "",
            "diplom": diplom, "effectif": str(effectif), "etablissement_id_paysage": "PAY1",
            "etablissement_lib": "Université de Tours", "etablissement_id_uai": "0370800U",
            "implantation_code_commune": commune, "etablissement_code_commune": commune, "etablissement_commune": "Tours",
            "etablissement_region": "Centre-Val de Loire", "etablissement_academie": "Orléans-Tours",
            "etablissement_id_departement": "D037", "sect_disciplinaire": sect, "sect_disciplinaire_lib": "Sciences de la vie",
            "discipline": "09"}


SISE = [
    _l("Licence professionnelle", "Sans précision", "Bio-industries et biotechnologies", "3000001", 25),
    _l("Licence professionnelle", "Sans précision", "Bio-industries et biotechnologies", "3000001", 5),  # même clé
    _l("Licence LMD", "3ème année", "Biologie", "2000001", 60),        # ancrée : pas de fiche neuve
    _l("Licence LMD", "3ème année", "Administration publique", "2000002", 40),   # sans ancre : fiche neuve
    _l("Master LMD", "2ème année", "Biologie santé", "4000001", 30),   # sans ancre : fiche neuve
]
CENTRES = {"37261": {"code": "37261", "nom": "Tours", "centre": {"coordinates": [0.69, 47.39]}, "codeDepartement": "37"}}
SERVIES = {("PAY1", "licence", "BIOLOGIE")}


def _construire(monkeypatch, levier=None, master_voisin=False):
    exclues = {"licence_pro|PAY1|3000001"} if levier in ("exclusion_ignoree", "exclusion") else set()
    monkeypatch.setattr(gf, "exclusions", lambda chemin=None: exclues)
    if levier == "exclusion":   # la liste seule, sans sabotage
        levier = None
    if levier:
        monkeypatch.setenv("ORIENTIA_SABOTAGE_FICHES_SISE", levier)
    else:
        monkeypatch.delenv("ORIENTIA_SABOTAGE_FICHES_SISE", raising=False)
    c, formations = Constructeur(), []
    lieux = [{"id": "psup:9", "code_departement": "37", "departement": "Indre-et-Loire"}]   # un lieu déjà en base
    if master_voisin:   # même mention, autre établissement du département (co-accréditation)
        formations.append({"id": "mm:7", "espace": "mm", "type": "master", "intitule": "BIOLOGIE SANTE - Parcours X",
                           "filiere": "BIOLOGIE SANTE"})
        lieux.append({"id": "mm:7", "code_departement": "37", "departement": "Indre-et-Loire"})
        formations.append({"id": "psup:8", "espace": "psup", "type": "autre", "type_libelle": "Licence professionnelle",
                           "intitule": "Licence professionnelle - En apprentissage - Bio-industries et biotechnologies "
                                       "parcours Y", "filiere": "x"})
        lieux.append({"id": "psup:8", "code_departement": "37", "departement": "Indre-et-Loire"})
    f = gf.FichesSise(c, formations, lieux, SISE, CENTRES, {("sect", "06"): "vie"}, Inclusion(), SERVIES)
    f.construire()
    return c.g, formations, lieux


def _base(g, formations, lieux=()) -> sqlite3.Connection:
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE formation (id, type, filiere, intitule, espace, type_libelle)")
    con.execute("CREATE TABLE lieu (id, code_departement)")
    con.execute("CREATE TABLE noeud (noeud_id, cree_par_regle, libelle, attributs_json)")
    con.execute("CREATE TABLE fait (portee, indicateur, population)")
    con.execute("CREATE TABLE identifiant (noeud_id, systeme, valeur, source_id)")
    con.execute("CREATE TABLE lien (de, vers, regle_id)")
    con.executemany("INSERT INTO lien VALUES (?,?,?)", [(l["de"], l["vers"], l["regle_id"]) for l in g.lien.values()])
    con.executemany("INSERT INTO formation VALUES (?,?,?,?,?,?)", [(f["id"], f["type"], f.get("filiere"), f["intitule"],
                                                                    f["espace"], f.get("type_libelle")) for f in formations])
    con.executemany("INSERT INTO lieu VALUES (?,?)", [(l["id"], l.get("code_departement")) for l in lieux])
    con.executemany("INSERT INTO noeud VALUES (?,?,?,?)", [(n["noeud_id"], n["cree_par_regle"], n["libelle"],
                                                            n.get("attributs_json"))
                                                           for n in g.noeud.values()])
    con.executemany("INSERT INTO fait VALUES (?,?,?)", [(x["portee"], x["indicateur"], x.get("population"))
                                                        for x in g.fait.values()])
    con.executemany("INSERT INTO identifiant VALUES (?,?,?,?)",
                    [(i["noeud_id"], i["systeme"], i["valeur"], i["source_id"]) for i in g.identifiant.values()])
    return con


def test_fiches_neuves_et_rien_d_autre(monkeypatch):
    g, formations, lieux = _construire(monkeypatch)
    par = {f["type_libelle"] + ":" + f["filiere"]: f for f in formations}
    assert set(par) == {"Licence professionnelle:Bio-industries et biotechnologies", "Master:Biologie santé"}   # aucune L3
    lp = par["Licence professionnelle:Bio-industries et biotechnologies"]
    assert lp["espace"] == "univ" and lp["type"] == "autre" and lp["domaine"] == su.DOMAINE and lp["apprentissage"] == 0
    assert {l["id"]: l.get("commune") for l in lieux}[lp["id"]] == "Tours"
    assert {l["id"]: l["departement"] for l in lieux}[lp["id"]] == "Indre-et-Loire"
    inscrits = [x for x in g.fait.values() if x["portee"] == f"an:sise:fiche:{lp['id']}"]
    assert [(x["indicateur"], x["valeur_num"], x["denombre_par_nous"]) for x in inscrits] == [("inscrits_lp", 30, 1)]
    assert ("domaine_cle_site" in {s for (n, s, v) in g.identifiant if n == lp["id"]})
    assert g.lien[(lp["id"], su.POSTE_SITE, "rangee_dans")]["role"] == "principal"


def test_controle_vert(monkeypatch):
    g, formations, lieux = _construire(monkeypatch)
    assert gf.controler(_base(g, formations, lieux)) == {}


def test_m2_co_accreditee_et_lp_jumelle_non_creees(monkeypatch):
    g, formations, lieux = _construire(monkeypatch, master_voisin=True)
    assert not any(f["espace"] == "univ" and f["type"] in ("master", "autre") for f in formations)
    assert gf.controler(_base(g, formations, lieux)) == {}


@pytest.mark.parametrize("levier,controle", [("fiche_sans_cle", "T-SISE-FICHE"), ("fiche_avec_capacite", "T-SISE-FICHE"),
                                              ("libelle_entree", "T-SISE-LIBELLE"), ("l3_creee", "T-SISE-DOUBLON"),
                                              ("m2_coaccredite", "T-SISE-DOUBLON"),
                                              ("lp_double", "T-SISE-DOUBLON"), ("exclusion_ignoree", "T-SISE-DOUBLON"),
                                              ("lp_annee_l3", "T-LP-A-PART")])
def test_falsification(levier, controle, monkeypatch):
    g, formations, lieux = _construire(monkeypatch, levier,
                                       master_voisin=levier in ("l3_creee", "m2_coaccredite", "lp_double"))
    assert gf.controler(_base(g, formations, lieux)).get(controle), levier


def test_aucun_libelle_ne_dit_entree(monkeypatch):
    g, formations, _ = _construire(monkeypatch)
    assert not any("entrée" in f["intitule"].lower() for f in formations)
    assert any(f["intitule"].endswith("2e année (M2)") for f in formations)


def test_departement_sise():
    assert gf._dep("D037") == "37" and gf._dep("D971") == "971" and gf._dep(None) is None


def test_arrondissement_rattache_a_sa_commune(monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_FICHES_SISE", raising=False)
    c, formations, lieux = Constructeur(), [], []
    centres = {**CENTRES, "75056": {"code": "75056", "nom": "Paris", "centre": {"coordinates": [2.35, 48.86]},
                                    "codeDepartement": "75"}}
    gf.FichesSise(c, formations, lieux, [_l("Licence professionnelle", "Sans précision", "Edition", "3000009", 10,
                                            commune="75106")], centres, {("sect", "06"): "vie"}, Inclusion(), set()).construire()
    assert (lieux[0]["commune"], lieux[0]["code_insee"], lieux[0]["arrondissement"]) == ("Paris", "75056", "75106")



class ConstructeurInsertion(Constructeur):
    proj_insertion = [{"colonne": "taux_emploi_salarie_fr_12m"}, {"colonne": "salaire_median_net_12m_eur"}]

    def _faits_ligne(self, noeud, ligne, communs, effectifs):
        self.g.ajouter_fait({"portee": noeud, "indicateur": "taux_emploi_salarie_fr", "valeur_num":
                             ligne["taux_emploi_salarie_fr_12m"], "horizon_mois": 12, "millesime": communs["millesime"]})


def _ins(diplome, paysage="PAY1", promo="2024", taux="85"):
    return {"id": f"I{diplome}{promo}", "type_diplome_long": "Licence professionnelle", "type_diplome": "Licence professionnelle",
            "id_paysage": paysage, "id_paysage_actuel": paysage, "diplome": diplome, "promo": promo,
            "uo_lib": "Université de Tours", "libelle_diplome": "Bio-industries", "etablissement": "0370800U",
            "sectdis_lib": "Sciences de la vie", "tx_sortants_en_emploi_sal_fr_12": taux}


@pytest.mark.parametrize("levier", [None, "fiche_sans_cle"])
def test_insertion_licence_pro_meme_code(levier, monkeypatch):
    if levier:
        monkeypatch.setenv("ORIENTIA_SABOTAGE_FICHES_SISE", levier)
    else:
        monkeypatch.delenv("ORIENTIA_SABOTAGE_FICHES_SISE", raising=False)
    c, formations, valeurs = ConstructeurInsertion(), [], []
    gf.FichesSise(c, formations, [], SISE, CENTRES, {("sect", "06"): "vie"}, Inclusion(), SERVIES, valeurs,
                  [_ins("3000001"), _ins("3000001", promo="2023"), _ins("9999999")]).construire()
    lp = next(f for f in formations if f["type_libelle"] == "Licence professionnelle")
    noeud = "de:insersup:PAY1:3000001"
    assert (lp["id"], noeud, "releve_de") in c.g.lien
    assert [v for v in valeurs if v["id"] == lp["id"]][0]["millesime"] == "promotion 2024"
    assert [f["valeur_num"] for f in c.g.fait.values() if f["portee"] == noeud] == [85.0]


def test_insertion_falsification_autre_code():
    """Le contrôle refuse une insertion venue d'un autre code de diplôme (lien posé à la main, comme un sabotage)."""
    c, formations = ConstructeurInsertion(), []
    gf.FichesSise(c, formations, [], SISE, CENTRES, {("sect", "06"): "vie"}, Inclusion(), SERVIES, [],
                  [_ins("3000001")]).construire()
    lp = next(f for f in formations if f["type_libelle"] == "Licence professionnelle")
    c.g.ajouter_noeud("de:insersup:PAY1:9999999", "diplome_etablissement", "x", gf.REGLE_INSERTION)
    c.g.ajouter_identifiant("de:insersup:PAY1:9999999", "sise_diplome", "9999999")
    c.g.ajouter_lien(lp["id"], "de:insersup:PAY1:9999999", gf.REGLE_INSERTION, "v")
    assert gf.controler(_base(c.g, formations)).get("T-SISE-FICHE")


def test_exclusion_relue_retire_la_fiche(monkeypatch):
    g, formations, lieux = _construire(monkeypatch, "exclusion")
    assert not any(f["type_libelle"] == "Licence professionnelle" for f in formations)
    assert gf.controler(_base(g, formations, lieux)) == {}


def test_liste_d_exclusion_du_depot_lisible():
    assert {"M2|klrvr|master|BIOLOGIE SANTE", "M2|cqyN7|master|MATHEMATIQUES"} <= gf.exclusions()


def test_licence_pro_formation_a_part(monkeypatch):
    """Matteo 15610 (17/11) : une licence pro n'est pas la 3e année d'une licence ; son année de graphe est « LP »."""
    g, formations, lieux = _construire(monkeypatch)
    lp = next(f for f in formations if f["type_libelle"] == "Licence professionnelle")
    assert json.loads(g.noeud[lp["id"]]["attributs_json"])["annee"] == "LP"
    assert lp["intitule"].startswith("Licence professionnelle") and not gf.ANNEE_DE_LICENCE.search(lp["intitule"])
    assert gf.controler_lp_a_part(_base(g, formations, lieux)) == {}


def test_lp_a_part_rougit_sur_un_intitule_d_annee(monkeypatch):
    g, formations, lieux = _construire(monkeypatch)
    lp = next(f for f in formations if f["type_libelle"] == "Licence professionnelle")
    lp["intitule"] += ", 3e année (L3)"
    assert gf.controler_lp_a_part(_base(g, formations, lieux))["T-LP-A-PART"][0][0] == lp["id"]


def test_mention_sise_en_2_ou_3_ans():
    assert gf.en_2_ou_3_ans([{"typ_diplome_lib": "Licence professionnelle en 2 ou 3 ans"}])
    assert not gf.en_2_ou_3_ans([{"typ_diplome_lib": "Licence professionnelle"}])


def test_intitule_sise_sans_type_repete():
    assert gf.intitule_sise("Master", "Master integre franco-allemand", "2e année (M2)") == \
        "Master integre franco-allemand, 2e année (M2)"
    assert gf.intitule_sise("Master", "Droit", "2e année (M2)") == "Master Droit, 2e année (M2)"
    assert gf.intitule_sise("Licence professionnelle", "Optique", None) == "Licence professionnelle Optique"
