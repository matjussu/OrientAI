"""Lot 1 éco-gestion (ordre 2026-10-22-1450, contrat docs/domaines/eco_gestion/CONTRAT-domaine-eco-gestion.md, section 7) :
contrôles de construction et leurs leviers, vecteurs, périmètre (B119), voies de prépa éco (B118), sigles, DCG.

Base : celle du lot, relue (Matteo 13393, recopiée par docs/domaines/eco_gestion/lot1/recopier_13393.py). Les leviers des
contrôles se jouent sur une copie EN MÉMOIRE (aucune écriture disque) ; le témoin de l'outil (psup:47248 sans son
principal « Sciences de la vie ») sur une copie fichier, effacée à la fin du test. Identifiants des vecteurs : tirés du
JSON de mesure du 22/10 (docs/domaines/eco_gestion/mesures/perimetre_2026-10-22.json) quand il les porte, sinon de la
table du contrat (psup:15246, relevé dans la table `lien` de la base de prod), sinon par requête.
"""
from __future__ import annotations

import json
import os
import sqlite3
from pathlib import Path

import pytest

from src.collect import controles_eco, graphe_domaines
from src.v2.outils import Outils
from src.v2.pipeline import EtatConversation

RACINE = Path(__file__).resolve().parents[1]
BASE = Path(os.environ.get("METIERS_BASE", RACINE / "data/processed/base_etape_c.sqlite"))
MESURE = json.loads((RACINE / "docs/domaines/eco_gestion/mesures/perimetre_2026-10-22.json").read_text(encoding="utf-8"))


def _base_eco() -> bool:
    if not BASE.exists():
        return False
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        return con.execute("SELECT 1 FROM formation WHERE domaine_regle = 'E07' LIMIT 1").fetchone() is not None


pytestmark = pytest.mark.skipif(not _base_eco(), reason="base du lot 1 éco-gestion non construite (METIERS_BASE)")


def lecture() -> sqlite3.Connection:
    return sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)


def en_memoire() -> sqlite3.Connection:
    mem = sqlite3.connect(":memory:")
    with lecture() as src:
        src.backup(mem)
    return mem


@pytest.fixture(scope="module")
def outils() -> Outils:
    o = Outils(chemin_base=BASE, conversation=True, fil=True)
    o.activer_metiers(v06=True)
    o.activer_lot_v2()
    o.activer_perimetre()
    return o


def appel(o: Outils, outil: str, args: dict):
    return o.executer(outil, json.dumps(args, ensure_ascii=False), EtatConversation())


def dauphine(motif: str) -> str:
    ids = [i for _, i, lib in MESURE["dauphine"]["parcoursup_2025"] if motif in lib]
    assert len(ids) == 1, (motif, ids)
    return f"psup:{ids[0]}"


def master_dauphine(motif: str) -> str:
    ids = [i for i, _, mention in MESURE["monmaster_2025"]["dauphine_par_lieux_eco"] if motif in mention]
    assert ids, motif
    return f"mm:{ids[0]}"


# ── Contrôles de construction et leurs témoins ───────────────────────────────────────────────
def test_controles_eco_verts_sur_la_base_du_lot():
    with lecture() as con:
        assert controles_eco.controler(con) == {}


@pytest.mark.parametrize("levier, controle", [
    ("eco_perimetre_dcg_absent", "T-ECO-PERIMETRE"), ("eco_perimetre_hors_liste", "T-ECO-PERIMETRE"),
    ("eco_recouvrement", "T-ECO-RECOUVREMENT"), ("eco_affichage_hors_domaine", "T-ECO-AFFICHAGE"),
    ("eco_metier_rejete_expose", "T-ECO-METIER")])
def test_chaque_levier_eco_rougit_son_controle(levier, controle):
    con = en_memoire()
    controles_eco.saboter(con, levier)
    assert controle in controles_eco.controler(con)


@pytest.mark.parametrize("levier, controle", [
    ("rangement_eco_sans_principal", "T-PRINCIPAL"), ("rangement_eco_orphelin", "T-HIERARCHIE"),
    ("rangement_eco_sans_affichage", "T-AFFICHAGE")])
def test_rangements_etendus_au_domaine_rougissent_sur_une_fiche_eco(levier, controle):
    with lecture() as con:
        assert graphe_domaines.controler(con) == {}
    con = en_memoire()
    graphe_domaines.saboter(con, levier)
    fautes = graphe_domaines.controler(con)
    assert controle in fautes
    eco = {r[0] for r in con.execute("SELECT id FROM formation WHERE domaine = 'eco_gestion'")}
    noeuds_eco = {"dom:nsf:grp:314"}
    assert any(x[0] in eco | noeuds_eco for x in fautes[controle]), fautes[controle]


def test_references_du_perimetre_non_vides_et_egales_a_la_mesure():
    import csv
    with (RACINE / "data/reference/domaines/eco_perimetre_lot1.csv").open(encoding="utf-8") as fh:
        lignes = list(csv.DictReader(fh, delimiter=";"))
    par_source = {s: sum(1 for x in lignes if x["source"] == s) for s in {x["source"] for x in lignes}}
    # Mesure du 22/10, corrigée (CONTRAT, en-tête) : 1 182 Parcoursup, 175 apprentissage, 1 237 masters.
    assert par_source == {"parcoursup_2025": 1182, "parcoursup_apprentissage_2025": 175, "monmaster_2025": 1237}


# ── Vecteurs du contrat, section 7 ───────────────────────────────────────────────────────────
def test_vecteurs_dauphine():
    paris, londres = dauphine("Sciences des Organisations - Paris - Classique"), dauphine("Sciences des Organisations - Londres")
    double = next(i for i, d, _ in MESURE["dauphine"]["base_c_psup"] if d == "data_ia")
    with lecture() as con:
        assert con.execute("SELECT cle FROM rangement_lu WHERE id = ? AND role = 'principal'", (paris,)).fetchall() == [
            ("eco_gestion",)]
        uai, commune = con.execute("SELECT f.uai, l.commune FROM formation f JOIN lieu l ON l.id = f.id AND l.rang = 1 "
                                   "WHERE f.id = ?", (londres,)).fetchone()
        assert (uai, commune) == ("1320021F", "London")
        # Double IA et sciences des organisations : inchangée (domaine data_ia, principaux info et maths, mesurés sur la
        # base de prod 8f1827b322de le 22/10).
        assert con.execute("SELECT domaine FROM formation WHERE id = ?", (double,)).fetchone() == ("data_ia",)
        assert sorted(con.execute("SELECT cle FROM rangement_lu WHERE id = ? AND role = 'principal'", (double,))) == [
            ("info",), ("maths",)]
        for m in (master_dauphine("COMPTABILITE"), master_dauphine("INNOVATION")):
            etab, lieu = con.execute("SELECT f.etablissement, l.libelle FROM formation f JOIN lieu l ON l.id = f.id "
                                     "WHERE f.id = ? AND l.rang = 1", (m,)).fetchone()
            assert "Paris sciences et lettres" in etab and "Dauphine" in lieu


def test_vecteurs_inchanges_maths_las_miashs():
    with lecture() as con:
        # psup:15246 : table du contrat (double maths / éco-gestion), deux principaux.
        assert con.execute("SELECT domaine FROM formation WHERE id = 'psup:15246'").fetchone() == ("sciences_fondamentales",)
        assert sorted(con.execute("SELECT cle FROM rangement_lu WHERE id = 'psup:15246' AND role = 'principal'")) == [
            ("eco_gestion",), ("maths",)]
        las = con.execute("SELECT count(*), count(DISTINCT domaine), min(domaine) FROM formation WHERE type = 'las' "
                          "AND filiere IN ('Economie', 'Gestion', 'Economie et gestion')").fetchone()
        assert las[0] > 0 and las[1:] == (1, "sante")
        miashs = con.execute("SELECT count(*), count(DISTINCT domaine), min(domaine) FROM formation WHERE type = 'licence' "
                             "AND filiere LIKE 'Mathématiques et informatique appliquées%'").fetchone()
        assert miashs[0] > 0 and miashs[1:] == (1, "informatique")


def test_vecteur_jarvis_47248_vie_et_eco_10451_eco_seul(outils, tmp_path):
    def trouve(o, fid, intitule, dom):
        r = appel(o, "chercher_formations", {"intitule_contient": intitule, "domaines": [dom]})
        return fid in r.ids
    assert trouve(outils, "psup:47248", "Sciences biomédicales", "vie")
    assert trouve(outils, "psup:47248", "Sciences biomédicales", "eco_gestion")
    assert trouve(outils, "psup:10451", "Données et sociétés", "eco_gestion")
    assert not trouve(outils, "psup:10451", "Données et sociétés", "info")
    # Témoin : sans son principal sect:69, la double biomédicale n'est plus trouvée en « vie ».
    copie = tmp_path / "base_sans_69.sqlite"
    with lecture() as src, sqlite3.connect(copie) as dst:
        src.backup(dst)
        dst.execute("DELETE FROM lien WHERE de = 'psup:47248' AND vers = 'dom:sise:sect:69' AND nature = 'rangee_dans'")
    try:
        o = Outils(chemin_base=copie, conversation=True, fil=True)
        assert not trouve(o, "psup:47248", "Sciences biomédicales", "vie")
    finally:
        copie.unlink()


def test_vecteurs_requetes(outils):
    with lecture() as con:
        types = dict(con.execute("SELECT id, type FROM formation"))
        regle = dict(con.execute("SELECT id, domaine_regle FROM formation"))
    ecg = appel(outils, "chercher_formations", {"intitule_contient": "prépa ECG"})
    assert ecg.ids and all(regle[i] == "E05" for i in ecg.ids)               # plus aucune prépa scientifique
    lyon = appel(outils, "chercher_formations", {"intitule_contient": "économie", "communes": ["Lyon"],
                                                 "types": ["licence"]})
    assert lyon.ids and types[lyon.ids[0]] == "licence"                      # pas de LAS en tête
    dcg = appel(outils, "chercher_formations", {"intitule_contient": "DCG"})
    ecoles = dcg.meta.get("ecoles") or []
    principale = [i for i in dcg.ids if i not in ecoles]
    assert principale and all(regle[i] == "E07" for i in principale)
    # B591 (train V3b, 19/11, décision de Jarvis) : le bloc des écoles rend aujourd'hui la fiche de HEC « diplôme en
    # comptabilité et gestion financière » par l'expansion du sigle DCG (comptabilité, gestion) : un faux voisin, à part de
    # la liste des DCG, gardé au backlog. Assertion EXPLICITE sur le bloc tel qu'il est (base finale 6c6761484548) : le
    # jour où B591 est corrigé, ce test rougit et le dit.
    assert ecoles == ["univ:e083453af9a"]
    droit = appel(outils, "chercher_formations", {"intitule_contient": "droit", "types": ["licence"]})
    with lecture() as con:
        intitules = dict(con.execute("SELECT id, intitule FROM formation"))
    # Train P1 (base L3) : les licences de droit entrent par leur mention (lot L3) et le droit est couvert ; la note de
    # domaine non couvert n'a plus lieu (sur la v2p : 0 licence de droit pure, et la note).
    assert [i for i in droit.ids if intitules[i].startswith("Licence - Droit")]
    assert "Ma base ne couvre" not in droit.texte


# ── Périmètre (B119), prépas éco (B118), DCG ─────────────────────────────────────────────────
def test_perimetre_calcule_et_ses_leviers(outils, monkeypatch):
    from src.v2.perimetre import Perimetre
    from src.v2.perimetre import REGLES
    p = outils.perimetre
    # Train P1 (B180, base L3) : les 17 clés d'affichage relues sont couvertes, dans l'ordre d'affichage ; aucune non
    # couverte (sur la v2p : 4 couvertes, dont l'économie-gestion, et le droit non couvert).
    with lecture() as con:
        ordre = [r[0].removeprefix("dom:aff:") for r in con.execute(
            "SELECT noeud_id FROM noeud WHERE noeud_id LIKE 'dom:aff:%' "
            "AND json_extract(attributs_json, '$.statut') = 'valide' "
            "ORDER BY CAST(json_extract(attributs_json, '$.ordre') AS INTEGER)")]
    assert len(ordre) == 17 and p.couverts == tuple(ordre) and p.non_couverts == ()
    assert all(REGLES["phrase"][k] in p.phrase() for k in ordre) and "D'autres domaines" not in p.phrase()
    assert "l'économie et la gestion" in outils.perimetre_vide and "le droit" in outils.perimetre_vide
    with lecture() as con:
        monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "perimetre_fige")
        assert "économie" not in Perimetre.depuis_base(con).phrase()


def test_perimetre_non_couvert_mecanisme_garde():
    """La note et la phrase d'un domaine non couvert ne peuvent plus se produire sur la base L3 (tout est couvert) ; le
    mécanisme reste dans le code (une base future peut porter un domaine sans raison couverte) : gardé sur un périmètre
    construit, avec ses formes de la v2p."""
    from src.v2.perimetre import Perimetre
    p = Perimetre(couverts=("info", "eco_gestion"), non_couverts=("droit",),
                  libelles={"info": "Informatique", "eco_gestion": "Économie et gestion", "droit": "Droit"})
    assert "D'autres domaines (le droit) n'y apparaissent" in p.phrase()
    assert p.nommes("licence de droit à Lyon") == ["droit"] and p.nommes("licence d'économie") == []
    assert p.note(["droit"]).startswith("Ma base ne couvre le droit que par des formations rattachées")


def test_b132_ecoles_d_ingenieurs_rattachees_par_la_base(outils):
    """B132 : « sciences de l'ingénieur » est nommé non couvert, mais les écoles d'ingénieurs de la base sont dites
    rattachées au domaine qui les inclut (mesure du 22/10 : les 40 écoles d'ingénieurs sont incluses par l'informatique)."""
    # Train P1 (base L3) : plus aucun domaine non couvert, donc plus d'exemples de formations rattachées (ils ne sont
    # calculés que pour les domaines non couverts). Sur la v2p : écoles d'ingénieurs, prépas scientifiques, BTS CIEL.
    phrase = outils.perimetre.phrase()
    assert outils.perimetre.rattaches == () and "par exemple" not in phrase
    assert "les sciences de l'ingénieur" in phrase and "la physique-chimie" in phrase
    # Le levier `perimetre_sans_rattaches` n'a plus rien à retirer sur cette base : son témoin resterait vert sans rien
    # prouver (règle 9), il est retiré de ce test ; il redevient pertinent si un domaine redevient non couvert.


def test_prompt_v8_rempli_par_le_perimetre(outils):
    from src.v2 import prompt
    s = prompt.systeme({}, "v8", outils.perimetre.phrase())
    assert "{{PERIMETRE}}" not in s and outils.perimetre.phrase() in s
    with pytest.raises(ValueError):
        prompt.systeme({}, "v8")                    # emplacement sans phrase
    with pytest.raises(ValueError):
        prompt.systeme({}, "v7.1", "phrase")        # phrase sans emplacement


def test_b118_prepa_eco_sans_les_voies_scientifiques_et_son_temoin(outils, monkeypatch):
    for args in ({"mention": "prépa ECG"}, {"id": "psup:31267"}):
        t = appel(outils, "metiers", args).texte
        assert "BCE et Ecricome" in t and "étoilées" not in t and "X-ENS" not in t
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "prepa_eco_ignoree")
    assert "étoilées" in appel(outils, "metiers", {"id": "psup:31267"}).texte


def test_dcg_et_but_eco_reconnus_par_metiers(outils, monkeypatch):
    assert "comptabilité et de gestion" in appel(outils, "metiers", {"mention": "DCG"}).texte
    assert "gestion des entreprises et des administrations" in appel(outils, "metiers", {"mention": "BUT GEA"}).texte
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "dcg_mention_ignoree")
    assert appel(outils, "metiers", {"mention": "DCG"}).texte.startswith("erreur")
