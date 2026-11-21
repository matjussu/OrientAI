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
    for v in ("TSI", "TPC", "BCPST", "TB"):          # même nom, phrase de sa source recopiée telle quelle
        source = esr if voies[v]["source"] == "esr_cpge" else copie
        assert voies[v]["deuxiemes_annees"] == [v] and voies[v]["phrase"] in re.sub(r"\s+", " ", source)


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
    assert "Regroupements de la page SCEI de la" in t and "statistiques 2026" in t, t[:600]
    assert "pas encore le détail" not in t


@avec_base
def test_levier_voies_lot_a_ignorees_rougit(srv, levier):
    levier("prepa_voies_lot_a_ignorees")
    r = srv.executer("suites", {"mention": "PCSI"})      # sous le levier : l'erreur d'avant le lot
    assert "Regroupements de la page SCEI de la" not in r.texte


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
    # une liste toute partagée (TPC, CESI) n'a que la phrase des places partagées (contre-relecture R4 N4, 21/11)
    assert "Places : offertes à la session 2026 aux candidats de" in t or "Places « partagées » : communes" in t
    assert "au total" not in t
    assert not re.search(r"\(0 places?\b", t), "une ligne sans place se tait"


@avec_base
def test_levier_places_sommees_rougit(srv, levier):
    levier("prepa_places_sommees")
    assert "au total" in _suites(srv, mention="PCSI")


@avec_base
def test_places_interfilieres_marquees_et_hors_des_totaux(srv):
    """Mesure du 21/11 : les lignes étoilées de SCEI sont interfilières ; leurs places sont dites « partagées », jamais
    attribuées à la 2e année (constat R4 B2), et sorties du total de la banque. Témoin positif : la banque CCINP
    Inter-Filière de PC n'a que des lignes étoilées."""
    f = prepas.SCEI["filieres"]["PC"]
    b = next(x for x in f["banques"] if x["banque"] == "Banque épreuves CCINP Inter-Filière")
    assert b["lignes_places_communes"] and not b["places_filiere"]
    t = _suites(srv, mention="PC", concours="Banque épreuves CCINP Inter-Filière")
    assert re.search(r"\(\d+ places? partagées\)", t) and "elles ne sont pas réservées aux candidats de PC" in t
    assert not re.search(r"\(\d+ places?\)", t)        # aucune place de ce regroupement dite propre à la PC


@avec_base
def test_levier_places_partagees_attribuees_rougit(srv, levier):
    levier("prepa_places_partagees_attribuees")
    assert "partagées)" not in _suites(srv, mention="PC", concours="Banque épreuves CCINP Inter-Filière")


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
    assert f"{prepas._n(4880)} places sur les 18 programmes" in t    # espace fine insécable des milliers
    assert "Ecricome Prépa" in t and f"{prepas._n(1970)} places sur les 5 programmes" in t
    assert f"HEC Paris (programme grande école) : 415 (fiche : [{HEC_L3}] à Jouy-en-Josas)" in t
    assert "EXCELIA Business School (programme grande école) : 50 (je n'ai pas de fiche sur son entrée après prépa)" in t
    assert "ma base" not in t.split("Places offertes")[1]
    assert "ce document ne sépare pas l'ECG de l'ECT" in t
    assert "pas encore le détail" not in t


@avec_base
def test_commerce_concours_nomme(srv):
    t = _suites(srv, mention="ECG", concours="Ecricome")
    assert "par Ecricome Prépa" in t and "par BCE" not in t


@avec_base
def test_levier_commerce_par_nom_rougit(srv, levier):
    levier("prepa_commerce_par_nom")
    assert f"HEC Paris (programme grande école) : 415 (fiche : [{HEC_L3}]" not in _suites(srv, id=ECG_PARC)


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
    assert "ce document ne sépare pas l'ECG de l'ECT" not in _suites(srv, id=ECT_DUCHERE)


@avec_base
def test_controle_noeud_fiches_seul_clermont(srv):
    """Arbitrage 3 de Jarvis (21/11) : un programme dont le nœud et les fiches ne s'accordent pas le dit avec les deux
    nombres. Mesure du 21/11 sur la base servie : Clermont seul (nœud 60 = campus Clermont 40 + campus Marrakech 20,
    B597 de la couche 1). Un autre programme qui sortirait ici est un défaut à remonter, pas un compte à recaler."""
    c = srv._commerce_prepa()
    assert prepas.desaccords_noeud_fiches(c) == [("concours:bce", 7, 60, 40)]
    assert ("Clermont School of Business (programme grande école) : 60 places tous campus, dont 40 sur le campus de "
            "cette fiche et 20 sur un autre campus, sans fiche") in _suites(srv, id=ECG_PARC)


# ── 6. Millésime lu dans le fichier, phrase des bornes générée ───────────────────────────────────────────
def test_millesime_lu_dans_le_fichier_servi():
    assert prepas.MILLESIME == prepas.SCEI["source"]["millesime"] == "2026"
    assert "session 2026" in prepas.BORNES and "2025" not in prepas.BORNES and "l'an passé" not in prepas.BORNES
    assert "statistiques 2026" in prepas.LIBELLE_A_REPRENDRE


# ── 7. Retouches de la relecture du 21/11 (constats R1 à R4, classés par Jarvis) ─────────────────────────
SCEI_BRUT = RACINE / "data/raw/prepas/scei2026"
avec_pages = pytest.mark.skipif(not (SCEI_BRUT / "bcpst.html").exists(), reason="pages SCEI 2026 absentes (hors git)")


def test_aucune_ligne_gardee_n_est_un_total():
    """B1 (R1 B1, R2 C1). Contrôle INDÉPENDANT de la règle : la règle écarte sur la classe de la cellule, le contrôle lit
    le gras de la page, et la somme des places de chaque bloc doit égaler son total. Mesure du 21/11 : 177 totaux, 0 ligne
    gardée en gras, 0 bloc dont la somme diffère."""
    f = prepas.SCEI["filieres"]
    assert sum(len(x["agregats_ecartes"]) for x in f.values()) == 177
    assert not [e["ecole"] for x in f.values() for b in x["banques"] for e in b["ecoles"] if e["gras"]]
    blocs = 0
    for x in f.values():
        for b in x["banques"]:
            for c in b["concours"]:
                filles = [e for e in b["ecoles"] if e["concours"] == c["nom"]]
                assert len(filles) == c["lignes"] and c["lignes"] > 0, (b["banque"], c["nom"])
                if c["places"] is not None:
                    assert sum(e["places"] or 0 for e in filles) == c["places"], (b["banque"], c["nom"])
                blocs += 1
    assert blocs > 100                                    # une preuve sur zéro bloc échouerait
    g2e = next(b for b in f["BCPST"]["banques"] if b["banque"] == "G2E")
    assert (len(g2e["ecoles"]), g2e["places_filiere"]) == (23, 258)   # recompté sur la page par R1 et R2


@avec_pages
def test_levier_agregats_par_libelle_rougit(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "scei_agregats_par_libelle")
    g2e = next(b for b in cp.scei(SCEI_BRUT)["BCPST"]["banques"] if b["banque"] == "G2E")
    assert len(g2e["ecoles"]) == 25 and any(e["gras"] for e in g2e["ecoles"])   # les 2 totaux en minuscule repassent


@avec_base
def test_lycee_presentes_et_absentes_sans_affirmation_sans_source(srv):
    """B3 (R4 B2) : servi en prod sur 165 fiches avant le lot (mesure du 21/11), « pas de MP, PSI sur place (elle se fait
    alors dans un autre lycée) »."""
    t = _suites(srv, id="psup:39818")
    assert "présentes : MPI. Absentes de ce lycée : MP, PSI." in t
    assert "elle se fait alors" not in t and "sur place" not in t


@avec_base
def test_levier_lycee_phrase_avant_rougit(srv, levier):
    levier("prepa_lycee_phrase_avant")
    assert "Absentes de ce lycée" not in _suites(srv, id="psup:39818")


@avec_base
def test_regroupement_range_ses_ecoles_par_concours(srv):
    """B4 (R2 C5, R4 B3, contre-relecture du 21/11) : « ENS » en BCPST : 3 ENS sans total de concours, les Ponts et Mines
    Paris sous le total « Concours CCMP BCPST », 4 Centrale sous le leur. Le résumé ne donne aucun total sous le nom
    « ENS » (99 dont 70 aux ENS) ; la vue range les lignes comme la page, avec le total de chaque concours."""
    t = _suites(srv, mention="BCPST")
    assert ("ENS (9 écoles ou voies d'école ; les places se donnent concours par concours : les demander en nommant ce "
            "regroupement)") in t
    assert "99 places" not in t
    d = _suites(srv, mention="BCPST", concours="ENS")
    assert "Sans total de concours sur la page : ENS Ulm (21 places) ; ENS de Lyon (34 places) ; ENS Paris-Saclay (15 places)." in d
    assert ("Sous le total « Concours CCMP BCPST » (9 places pour la BCPST) : Ecole Nationale des Ponts et Chaussées "
            "(4 places) ; MINES Paris - PSL (5 places).") in d


@avec_base
def test_levier_banque_sans_concours_rougit(srv, levier):
    levier("prepa_banque_sans_concours")
    assert "Sans total de concours sur la page" not in _suites(srv, mention="BCPST", concours="ENS")
    assert "ENS (9 écoles ou voies d'école ; 99 places pour la BCPST)" in _suites(srv, mention="BCPST")


@avec_base
def test_petit_effectif_sans_pourcentage_et_egalites_dites(srv):
    """C2 (R4) : TPC, 28 intégrés ; pas de pourcentage sous SEUIL_PARTS, et les lignes à égalité au 5e rang toutes dites."""
    t = _suites(srv, mention="TPC")
    ligne = next(lg for lg in t.splitlines() if lg.startswith("- Distribution observée en TPC"))
    assert "28 intégrés seulement" in ligne and "%" not in ligne and "(à égalité : 7 lignes à 2 intégrés)" in ligne
    assert "%" in next(lg for lg in _suites(srv, mention="PCSI").splitlines() if "Distribution observée en PC" in lg)


@avec_base
def test_levier_parts_petits_effectifs_rougit(srv, levier):
    levier("prepa_parts_petits_effectifs")
    ligne = next(lg for lg in _suites(srv, mention="TPC").splitlines() if lg.startswith("- Distribution observée en TPC"))
    assert "%" in ligne


@avec_base
def test_libelle_qui_ne_nomme_pas_la_filiere_est_dit(srv):
    """C4 (R2 C2) : en TSI, 6 lignes dont le libellé ou le concours énumère des 2e années sans la TSI (mesure du 21/11) ;
    on ne tranche pas à la place de la page, on le dit. Témoin : l'apostrophe de SCEI (« Ingeni’Up ») demandée droite."""
    n = sum(1 for b in prepas.SCEI["filieres"]["TSI"]["banques"] for e in b["ecoles"] if e["hors_filiere_libelle"])
    assert n == 6
    t = _suites(srv, mention="TSI", concours="Ingeni'Up")
    assert t.count("[libellé de SCEI sans la TSI : ouverture à la TSI non établie par la page, à vérifier auprès du "
                   "concours]") == 5


def test_citations_portent_ce_qu_elles_affirment():
    """C6 (R1 m2, R4 C4) : la phrase citée en tête porte la 2e année ; une condition cite le sujet de « Elle »."""
    v = prepas.CHAINE["arrete"]["voies"]
    for voie in ("TSI", "TPC", "BCPST"):
        assert "première et seconde années" in v[voie]["phrase"]
    assert "TB" in v["TB"]["phrase"] and v["TB"]["source"] == "esr_cpge"
    for voie in ("MP2I", "PCSI"):
        assert v[voie]["option"].startswith("L'affectation des")


@avec_base
def test_commerce_toutes_les_fiches_et_la_phrase_entiere(srv):
    """C7 (R3 C2, C4) : toutes les fiches d'un programme multi-campus, avec leur commune ; la phrase du ministère avec
    celle qui dit que D1 et D2 sont d'autres voies."""
    t = _suites(srv, id=ECG_PARC)
    assert "Audencia Business School Nantes (programme grande école) : 525, places pour toute l'école, tous campus" in t
    assert "[univ:e4d377b4651] à Nantes" in t
    # banc du 21/11 (Q05) : la phrase du ministère est citée en deux morceaux exacts, D1 et D2 dits hors citation
    assert ("« La filière économique et commerciale prépare aux concours des écoles supérieures de commerce et de "
            "management (groupes BCE et Ecricome) […] »") in t
    assert "ainsi que des écoles normales supérieures" not in t
    assert "sont ceux de deux autres voies de la filière, D1 et D2, distinctes de l'ECG et de l'ECT" in t
    assert "sur les 18 programmes dont le document du ministère des places 2026 donne un nombre" in t


@avec_base
def test_levier_commerce_une_fiche_rougit(srv, levier):
    levier("prepa_commerce_une_fiche")
    assert "[univ:e4d377b4651] à Nantes" not in _suites(srv, id=ECG_PARC)


@avec_base
def test_levier_ministere_entier_rougit(srv, levier):
    levier("prepa_ministere_entier")
    assert "ainsi que des écoles normales supérieures" in _suites(srv, id=ECG_PARC)


@avec_base
def test_liste_identique_renvoie_a_la_precedente(srv):
    """Taille (demande a de Jarvis) : MPSI avec « Concours POLYTECH » ; mesure du 21/11 : la liste interfilière de la PSI
    (115 lignes) est celle de la MP et y renvoie, la MPI a son propre « Concours POLYTECH » (36 lignes) et reste entière.
    Aucune ligne perdue (C3 : plus de liste coupée)."""
    t = _suites(srv, mention="MPSI", concours="Concours POLYTECH")
    assert t.count("avec les mêmes places, que la liste de la MP ci-dessus") == 1
    assert "En MPI, regroupement « Concours POLYTECH » de la page SCEI (titre d'un bloc de la page) : 36 écoles" in t
    assert "autres, non listées" not in t
    i, j = t.index("- En MP, regroupement « Concours POLYTECH Inter-Filière »"), t.index("que la liste de la MP ci-dessus")
    assert i < j                                       # la liste visée est dans la même réponse, au-dessus du renvoi


@avec_base
def test_levier_listes_repetees_rougit(srv, levier):
    levier("prepa_listes_repetees")
    assert "que la liste de la" not in _suites(srv, mention="MPSI", concours="Concours POLYTECH")


@avec_base
def test_resume_simple_et_places_partagees_et_etrangers(srv):
    """Contrôle de Jarvis du 21/11 (R4 R1 et petits) : résumé régulier, sans les mots de structure de la page ;
    places partagées dites partout ; lignes pour candidats étrangers dites quand un total les compte (2 cas mesurés)."""
    mp = _suites(srv, mention="MP")
    assert "totaux de concours" not in mp and "sans total" not in mp.split("- Distribution")[0]
    assert "Groupe INSA (51 écoles ou voies d'école ; les places se donnent concours par concours" in mp
    assert "; 29 à places partagées)" in mp
    assert "265 places pour la MP, dont 1 place sur des lignes de SCEI pour candidats étrangers" in mp
    assert "254 places pour la PC, dont 2 places sur des lignes de SCEI pour candidats étrangers" in _suites(srv,
                                                                                                          mention="PC")
    assert "d'une banque à l'autre" not in mp


# ── 8. Retouches après le banc éclaireur du 21/11 (Q04 à Q07) ────────────────────────────────────────────
@avec_base
def test_mpsi_dit_ce_que_l_arrete_ecrit_pour_la_mpi(srv):
    """Q07 (B618) : l'article 2 soumet PSI et MPI aux articles 4 et 18 ; l'article 4 ne nomme que la PSI. La chaîne le
    dit, et cite l'article 18 (admission sur décision). Relu dans la copie le 21/11."""
    t = _suites(srv, mention="MPSI")
    assert "Pour la MPI : l'article 4 ne pose pas de condition d'option (il ne nomme que la PSI)" in t
    assert "(arrêté du 10/02/1995, art. 18) : « A l'issue de la première année d'études, les étudiants sont admis" in t
    assert "Pour la" not in _suites(srv, mention="PCSI")      # l'article 5 couvre PC et PSI : rien à dire


@avec_base
def test_levier_condition_muette_rougit(srv, levier):
    levier("prepa_condition_muette")
    assert "Pour la MPI" not in _suites(srv, mention="MPSI")


@avec_base
def test_document_des_places_n_est_pas_la_liste_de_la_banque(srv):
    """Q06 : « 18 programmes » lu comme « la BCE fédère 18 écoles »."""
    t = _suites(srv, id=ECG_PARC)
    assert "n'est pas la liste des écoles qui recrutent par BCE" in t


def test_libelle_interdit_d_attribuer_une_ecole_sans_le_detail():
    """Q04 : une école attribuée à un regroupement dont la sortie ne donnait que le résumé. Consigne de sortie de l'outil
    (le libellé à reprendre), pas du prompt ; garantie de texte, non falsifiable par levier."""
    assert "jamais une école rattachée à un regroupement dont le détail n'a pas été lu" in prepas.LIBELLE_A_REPRENDRE
