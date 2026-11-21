"""Lot A après prépa (ordre 2026-11-21-1235, conception `docs/catalogue/apres-prepa/CONCEPTION-lot-a.md`, section 2.5) :
les 8 voies scientifiques de 1re année par SCEI 2026, et les prépas de commerce câblées aux places 2026 de la couche 1.

Chaque garantie a son test et son levier (ORIENTIA_SABOTAGE_V2, ou une source falsifiée passée en argument pour le
collecteur) sous lequel le test doit rougir. La base est celle de `METIERS_BASE` (au lot A : la base servie
6c6761484548) ; sans elle, les tests qui lisent la base sont ignorés.
"""
from __future__ import annotations

import os
import re
import sqlite3
from pathlib import Path

import pytest

from src.collect import prepas as cp
from src.v2 import outils as o
from src.v2 import prepas

RACINE = Path(__file__).resolve().parents[1]
BASE = Path(os.environ.get("METIERS_BASE", RACINE / "data/processed/base_etape_c.sqlite"))
COPIE = RACINE / "data/procedures/copies/legi-cpge-organisation-1995.txt"
ESR = RACINE / "data/procedures/copies/esr-cpge-46496.txt"
PCSI_PARC, PTSI_LAZ, TSI_BRANLY, BCPST_PARC, TB_DUCHERE = "psup:8183", "psup:42999", "psup:8247", "psup:8184", "psup:8213"
ECG_PARC, ECT_DUCHERE, D1_RECAMIER, BL_PARC = "psup:31314", "psup:8214", "psup:8193", "psup:8187"
HEC_L3 = "univ:ea14baf1a08"     # fiche d'entrée après prépa de HEC Paris (couche 1), ligne 12 du document des places


def _base_couche1() -> bool:
    if not BASE.exists():
        return False
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        try:
            return con.execute("SELECT 1 FROM noeud WHERE noeud_id = 'concours:bce'").fetchone() is not None
        except sqlite3.Error:
            return False


avec_base = pytest.mark.skipif(not _base_couche1(), reason="base avec la couche 1 absente (METIERS_BASE)")


@pytest.fixture(scope="module")
def srv():
    """Les outils construits comme le serveur de prod v2w (src/api/v2.py, construire_service)."""
    x = o.Outils(chemin_base=BASE, conversation=True, fil=True, l4=True)
    x.activer_metiers(v06=True)
    x.activer_lot_v2()
    x.activer_memoire()
    x.activer_licence_pro()
    x.activer_perimetre()
    return x


@pytest.fixture
def levier(monkeypatch):
    return lambda nom: monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", nom)


def _suites(x, **a) -> str:
    r = x.executer("suites", a)
    assert r.erreur is None, r.texte
    return r.texte


# ── 1. Voie de 1re année vers 2e année : extraite de la source, recoupée, jamais tapée ─────────────────────
def test_deuxiemes_annees_lues_dans_l_arrete_et_le_ministere():
    """Compte indépendant : la ligne de la voie dans la copie de l'arrêté (PCSI, PTSI), les listes du ministère (l. 50
    et 51) pour les 8 voies et les 9 2e années."""
    copie, esr = COPIE.read_text(encoding="utf-8"), ESR.read_text(encoding="utf-8")
    voies = prepas.CHAINE["arrete"]["voies"]
    for voie, attendu in (("PCSI", {"PC", "PSI"}), ("PTSI", {"PT", "PSI"})):
        ligne = next(lg for lg in copie.splitlines() if f"({voie}) conduit en seconde année" in lg)
        assert set(re.findall(r"\((PC|PT|PSI)\)", ligne.split("conduit en seconde année", 1)[1])) == attendu
        assert set(voies[voie]["deuxiemes_annees"]) == attendu
    premiere = next(lg for lg in esr.splitlines() if lg.startswith("8 voies en première année"))
    seconde = next(lg for lg in esr.splitlines() if lg.startswith("9 voies en seconde année"))
    assert set(re.findall(r"[A-Z][A-Z0-9]+", premiere.split(":", 1)[1])) == set(voies) and len(voies) == 8
    assert {d for x in voies.values() for d in x["deuxiemes_annees"]} == set(
        re.findall(r"[A-Z][A-Z0-9]+", seconde.split(":", 1)[1])) == set(prepas.SCEI["filieres"])
    for v in ("TSI", "TPC", "BCPST", "TB"):          # même nom, phrase de la source recopiée telle quelle
        assert voies[v]["deuxiemes_annees"] == [v] and voies[v]["phrase"] in re.sub(r"\s+", " ", copie)


@pytest.mark.parametrize("ancien,nouveau", [
    ("(PCSI) conduit en seconde année, dans les conditions fixées aux articles 5 et 18 ci-dessous, à la classe de "
     "physique et chimie (PC)", "(PCSI) conduit en seconde année, dans les conditions fixées aux articles 5 et 18 "
     "ci-dessous, à la classe de physique et technologie (PT)"),
    ("Les classes de technologie et biologie (TB) sont destinées", "Les classes de technologie (TB) sont prévues")])
def test_levier_source_falsifiee_arrete_la_construction(tmp_path, ancien, nouveau):
    """Levier par injection : une copie de l'arrêté falsifiée (une 2e année changée, une phrase disparue) arrête le
    collecteur ; rien n'est servi qui ne soit dans la source."""
    t = COPIE.read_text(encoding="utf-8")
    assert ancien in t
    faux = tmp_path / "arrete.txt"
    faux.write_text(t.replace(ancien, nouveau), encoding="utf-8")
    cp.voies_arrete(COPIE, ESR)                               # témoin : la vraie copie passe
    with pytest.raises(ValueError):
        cp.voies_arrete(faux, ESR)


def test_levier_ministere_falsifie_arrete_la_construction(tmp_path):
    t = ESR.read_text(encoding="utf-8")
    faux = tmp_path / "esr.txt"
    faux.write_text(t.replace("BCPST, TSI, TPC et TB,", "BCPST, TSI et TPC,"), encoding="utf-8")
    with pytest.raises(ValueError):
        cp.voies_arrete(COPIE, faux)


# ── 2. Une voie couverte reçoit une chaîne, jamais « pas encore le détail » ───────────────────────────────
CAS_VOIES = [{"id": PCSI_PARC}, {"id": PTSI_LAZ}, {"id": TSI_BRANLY}, {"id": BCPST_PARC}, {"id": TB_DUCHERE},
             {"mention": "PCSI"}, {"mention": "physique, chimie et sciences de l'ingénieur"}, {"mention": "PTSI"},
             {"mention": "TSI"}, {"mention": "TPC"}, {"mention": "BCPST"}, {"mention": "TB"}, {"mention": "prépa TB"},
             {"mention": "prépa PC"}, {"mention": "PC*"}, {"mention": "PT"}]


@avec_base
@pytest.mark.parametrize("a", CAS_VOIES)
def test_voie_couverte_recoit_la_chaine(srv, a):
    t = _suites(srv, **a)
    assert "Banques de concours ouvertes à la" in t and "SCEI, statistiques 2026" in t, t[:600]
    assert "pas encore le détail" not in t


@avec_base
def test_levier_voies_lot_a_ignorees_rougit(srv, levier):
    levier("prepa_voies_lot_a_ignorees")
    r = srv.executer("suites", {"mention": "PCSI"})      # sous le levier : l'erreur d'avant le lot
    assert "Banques de concours ouvertes à la" not in r.texte


@pytest.mark.parametrize("texte,voie", [("TB", "TB"), ("prépa TB", "TB"), ("classe préparatoire technologie et biologie",
                                                                           "TB"),
                                         ("mention TB", None), ("bac TB", None), ("j'ai eu TB au bac", None),
                                         ("prépa véto", "CPGE"), ("PT*", "2e:PT"), ("PC étoile", "2e:PC"),
                                         ("B/L", "LITT"), ("A/L", "LITT"), ("licence B/L", None)])
def test_tb_ne_se_lit_qu_en_contexte(texte, voie):
    """« TB » est aussi la mention très bien : son sigle seul, ou à côté d'un mot de prépa ; jamais « mention TB »."""
    assert prepas.voie_demandee(texte) == voie


# ── 3. La phrase « pas encore le détail » nomme exactement les voies couvertes ───────────────────────────
@avec_base
@pytest.mark.parametrize("a", [{"id": D1_RECAMIER}, {"id": BL_PARC}, {"mention": "hypokhâgne"}])
def test_hors_lot_nomme_les_voies_couvertes(srv, a):
    t = _suites(srv, **a)
    assert "pas encore le détail" in t
    assert "MPSI, MP2I, PCSI, PTSI, TSI, TPC, BCPST, TB, ECG et ECT" in t
    assert "Places offertes en 2026" not in t


@avec_base
def test_levier_hors_lot_liste_figee_rougit(srv, levier):
    levier("prepa_hors_lot_liste_figee")
    assert "MPSI, MP2I, PCSI" not in _suites(srv, id=D1_RECAMIER)


# ── 4. Places SCEI : propres à la 2e année, jamais additionnées entre banques, jamais « 0 place » ──────────
@avec_base
@pytest.mark.parametrize("a", [{"mention": "PCSI"}, {"mention": "MPSI"}, {"mention": "TSI"},
                               {"mention": "PC", "concours": "Mines-Ponts"}, {"mention": "TPC", "concours": "CESI"}])
def test_places_dites_par_2e_annee_jamais_sommees(srv, a):
    t = _suites(srv, **a)
    assert "Places : offertes à la session 2026 aux candidats de" in t
    assert "au total" not in t
    assert not re.search(r"\(0 places?\b", t), "une ligne sans place se tait"


@avec_base
def test_levier_places_sommees_rougit(srv, levier):
    levier("prepa_places_sommees")
    assert "au total" in _suites(srv, mention="PCSI")


@avec_base
def test_places_interfilieres_marquees_et_hors_des_totaux(srv):
    """Mesure du 21/11 : les lignes étoilées de SCEI sont interfilières ; leurs places sont marquées « * » et sorties du
    total de la banque. Témoin positif : la banque CCINP Inter-Filière de PC a des lignes étoilées."""
    f = prepas.SCEI["filieres"]["PC"]
    b = next(x for x in f["banques"] if x["banque"] == "Banque épreuves CCINP Inter-Filière")
    assert b["lignes_places_communes"] and not b["places_filiere"]
    t = _suites(srv, mention="PC", concours="Banque épreuves CCINP Inter-Filière")
    assert re.search(r"\(\d+ places?\*\)", t) and "« * » : places communes à plusieurs 2e années" in t


@avec_base
def test_banques_a_egalite_toutes_rendues(srv):
    """« Agro-Véto » en BCPST : les deux banques AGRO et VÉTO (l'ancienne règle n'en gardait qu'une)."""
    t = _suites(srv, mention="BCPST", concours="Agro-Véto")
    assert "« CPGE BCPST AGRO »" in t and "« CPGE BCPST VÉTO »" in t
    assert prepas._banques_demandees("Banque épreuves CCINP", "PC") == [
        b for b in prepas._banques("PC") if b["banque"] == "Banque épreuves CCINP"]   # un nom exact l'emporte seul


# ── 5. Commerce : la ligne du document (n) joint le programme et sa fiche ─────────────────────────────────
@avec_base
@pytest.mark.parametrize("a", [{"id": ECG_PARC}, {"id": ECT_DUCHERE}, {"mention": "ECG"}, {"mention": "prépa HEC"}])
def test_commerce_rend_les_places_par_programme_et_la_fiche(srv, a):
    t = _suites(srv, **a)
    assert "Places offertes en 2026 aux candidats de prépa par BCE" in t
    assert f"{prepas._n(4880)} places sur 18 programmes" in t        # espace fine insécable des milliers
    assert "Ecricome Prépa" in t and f"{prepas._n(1970)} places sur 5 programmes" in t
    assert f"[{HEC_L3}] HEC Paris (programme grande école) : 415" in t
    assert "EXCELIA Business School (programme grande école) : 50 (pas de fiche d'entrée après prépa" in t
    assert "le document ne sépare pas l'ECG de l'ECT" in t
    assert "pas encore le détail" not in t


@avec_base
def test_commerce_concours_nomme(srv):
    t = _suites(srv, mention="ECG", concours="Ecricome")
    assert "par Ecricome Prépa" in t and "par BCE" not in t


@avec_base
def test_levier_commerce_par_nom_rougit(srv, levier):
    levier("prepa_commerce_par_nom")
    assert f"[{HEC_L3}] HEC Paris (programme grande école) : 415" not in _suites(srv, id=ECG_PARC)


@avec_base
def test_fiche_citee_porte_la_ligne_du_programme(srv):
    """Chaque fiche citée dans la chaîne porte, dans ses places, la ligne `n` du programme qu'elle accompagne."""
    c = srv._commerce_prepa()
    for cid in prepas.BANQUES_COMMERCE:
        progs = c["noeuds"][cid]["ecoles"]
        assert progs                                               # une preuve sur zéro programme échouerait
        for p in progs:
            for fid in c["par_n"].get(p["n"], []):
                assert any(x["n"] == p["n"] for x in c["places"][fid]), (cid, p["n"], fid)
    assert sum(1 for cid in prepas.BANQUES_COMMERCE for p in c["noeuds"][cid]["ecoles"] if c["par_n"].get(p["n"])) == 21


@avec_base
@pytest.mark.parametrize("a", [{"id": BL_PARC}, {"id": D1_RECAMIER}, {"mention": "hypokhâgne"}])
def test_litteraire_et_d1_d2_jamais_les_places_de_commerce(srv, a):
    assert "Places offertes en 2026" not in _suites(srv, **a)


@avec_base
def test_levier_commerce_partout_rougit(srv, levier):
    levier("prepa_commerce_partout")
    assert "Places offertes en 2026" in _suites(srv, id=BL_PARC)


@avec_base
def test_levier_ect_part_inventee_rougit(srv, levier):
    levier("prepa_ect_part_inventee")
    assert "le document ne sépare pas l'ECG de l'ECT" not in _suites(srv, id=ECT_DUCHERE)


@avec_base
def test_controle_noeud_fiches_seul_clermont(srv):
    """Arbitrage 3 de Jarvis (21/11) : un programme dont le nœud et les fiches ne s'accordent pas le dit avec les deux
    nombres. Mesure du 21/11 sur la base servie : Clermont seul (nœud 60 = campus Clermont 40 + campus Marrakech 20,
    B597 de la couche 1). Un autre programme qui sortirait ici est un défaut à remonter, pas un compte à recaler."""
    c = srv._commerce_prepa()
    assert prepas.desaccords_noeud_fiches(c) == [("concours:bce", 7, 60, 40)]
    assert "Clermont School of Business (programme grande école) : 60 places tous campus, dont 40 sur le campus de la " \
           "fiche" in _suites(srv, id=ECG_PARC)


# ── 6. Millésime lu dans le fichier, phrase des bornes générée ───────────────────────────────────────────
def test_millesime_lu_dans_le_fichier_servi():
    assert prepas.MILLESIME == prepas.SCEI["source"]["millesime"] == "2026"
    assert "session 2026" in prepas.BORNES and "2025" not in prepas.BORNES and "l'an passé" not in prepas.BORNES
    assert "statistiques 2026" in prepas.LIBELLE_A_REPRENDRE
