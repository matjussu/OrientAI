"""Métiers (contrat docs/metiers/CONTRAT-metiers.md v0.2) : contrôles, sabotages, vues, outil `metiers` (v2h), C5.

La base est celle de la construction métiers : `METIERS_BASE=<chemin>` (par défaut data/processed/base_etape_c.sqlite),
reconnue à ses noeuds `metier`. Sans elle, les tests qui la lisent sont ignorés ; le rapport de phase B les joue avec
la base construite et compte les ignorés (0 attendu).

Depuis la relecture de Matteo (11546, puis 11551 pour L5), la base porte ses décisions : 23 mentions et 2 alias
valides, 4 liens retirés, étapes L1 à L5 et F1 à F10 valides. Les témoins qui demandent un autre état
(alias non relu, L5 validée) le simulent sur une COPIE, jamais dans les fichiers de référence.
"""
from __future__ import annotations

import csv
import hashlib
import json
import os
import shutil
import sqlite3
from pathlib import Path

import pytest

from src.collect import graphe_debouches as gd
from src.collect import graphe_metiers as gm
from src.v2 import metiers as mt
from src.v2 import verificateur as vf

RACINE = Path(__file__).resolve().parents[1]
BASE = Path(os.environ.get("METIERS_BASE", RACINE / "data/processed/base_etape_c.sqlite"))


def _base_metiers() -> bool:
    if not BASE.exists():
        return False
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        return con.execute("SELECT 1 FROM noeud WHERE type_noeud = 'metier' LIMIT 1").fetchone() is not None


SANS_BASE = pytest.mark.skipif(not _base_metiers(), reason="base métiers non construite (METIERS_BASE)")
CIBLES = {
    "metier_par_ressemblance": "T-METIER-EXACT",
    "metier_sans_relecture": "T-METIER-RELU",
    "metier_sens_observe": "T-METIER-NATURE",
    "metier_salaire": "T-METIER-INDICATEURS",
    # Vague métiers (ordre 2026-11-16-2350, src.collect.metiers_vm).
    "metier_salaire_chiffre_altere": "T-METIER-SALAIRE-EXACT",
    "metier_salaire_autre_fiche": "T-METIER-SALAIRE-EXACT",
    "metier_salaire_coupe": "T-METIER-SALAIRE-EXACT",
    "metier_salaire_perdu": "T-METIER-SALAIRE-COMPTE",
    "metier_salaire_numerique": "T-METIER-SANS-CALCUL",
    "metier_salaire_exclu": "T-METIER-SALAIRE-EXCLU",
    "metier_salaire_suspect_non_relu": "T-METIER-SALAIRE-RELU",
    "metier_marche_altere": "T-METIER-SALAIRE-EXACT",
    "metier_citee_inventee": "T-METIER-CITEES",
    "metier_citee_rejetee": "T-METIER-REJET-CACHE",
    "metier_lp_autre_for": "T-METIER-EXACT",
    "metier_lp_regle_inversee": "T-METIER-L3",                 # règle de Matteo 15603
    "metier_lp_propose_reste": "T-METIER-L3",
    "metier_vue_source_nulle": "T-VUE-PROJECTION",            # B451 (17/11)
    "metier_source_fermee": "T-METIER-LICENCE",
    "metier_statut_expose": "T-METIER-STATUT",
    "metier_decision_orpheline": "T-METIER-DECIDE",
    "etape_extrait_paraphrase": "T-ETAPE-EXTRAIT",
    "etape_transition_echue": "T-ETAPE-PERIODE",
    "metier_nom_invente": "T-METIER-NOMS",
    "metier_sante_autre_diplome": "T-SANTE-RELEVE",       # couverture, lot 2 (ordre 2026-10-07-1611)
    "etape_nsi_hors_informatique": "T-ETAPE-NSI",          # B15 (ordre 2026-10-08-0820)
    "metier_lot4_autre_option": "T-LOT4-RELEVE",           # couverture, lot 4 (même ordre)
    "metier_lot4_parcours_non_ouvert": "T-LOT4-RELEVE",
    "metier_cs_relie_au_bts": "T-LOT4-RELEVE",             # B16 (ordre 2026-10-08-1350)
}
SIMULATION = "simulation-test"


def lecture(p: Path) -> sqlite3.Connection:
    return sqlite3.connect(f"file:{p}?mode=ro", uri=True)


def copie(tmp_path: Path) -> Path:
    c = tmp_path / "base.sqlite"
    shutil.copyfile(BASE, c)
    return c


def simuler(chemin: Path, sql: str) -> None:
    """Un autre état de relecture, sur une copie seulement (témoins)."""
    with sqlite3.connect(chemin) as con:
        con.execute(sql)


# ── Construction ───────────────────────────────────────────────────────────────────────────
def test_chaque_sabotage_a_sa_cible():
    noms = {n for n in gd.SABOTAGES if n.startswith(("metier_", "etape_"))}
    assert noms == set(CIBLES) | {"metier_brut_altere"}


@SANS_BASE
def test_base_propre_verte():
    assert gm.controler(lecture(BASE)) == {}


@pytest.fixture(scope="module")
def base_en_memoire():
    """La base lue une fois en mémoire. Mesure du 17/11 : une copie disque par levier (36 leviers, 420 Mo chacune)
    écrirait environ 15 Go sous tmp_path, que pytest garde après le run, avec C: à 11,7 Go libres."""
    ref = sqlite3.connect(":memory:")
    with lecture(BASE) as disque:
        disque.backup(ref)
    yield ref
    ref.close()


@SANS_BASE
@pytest.mark.parametrize("nom", sorted(CIBLES))
def test_sabotage_rougit_sa_cible(nom, base_en_memoire):
    con = sqlite3.connect(":memory:")
    base_en_memoire.backup(con)
    try:
        assert CIBLES[nom] not in gm.controler(con)
        gd.saboter(con, nom)
        assert CIBLES[nom] in gm.controler(con), f"{nom} n'a pas fait rougir {CIBLES[nom]}"
    finally:
        con.close()


def test_page_alteree_refusee(monkeypatch):
    gm.Sources.charger_pages()
    monkeypatch.setenv("ORIENTIA_SABOTAGE_SOCLE", "metier_brut_altere")
    with pytest.raises(ValueError, match="T-SOURCE"):
        gm.Sources.charger_pages()


def _brut_onisep() -> bool:
    from src.collect.sources_officielles import SOURCES
    return (RACINE / SOURCES[gm.SOURCE_FICHES].chemin).exists()


# L'extrait L5 se relit dans le brut Onisep (hors git, comme la base) : absent de la CI, présent là où la base se
# construit. Sans lui, le test est ignoré et compté comme tel, jamais vert à vide.
@pytest.mark.skipif(not _brut_onisep(), reason="brut Onisep absent (hors git) : python -m src.collect.sources_officielles --telecharger")
def test_extraits_releves_se_relisent_dans_leur_page():
    etapes = gm.ReferencesMetiers.charger().etapes
    # 15 lignes relues (11546, 11551) ; 12 lignes de la voie NSI (B15, ordre 2026-10-08-0820), relues en 11812.
    b15 = {"L6", "L7", "L8", *(f"F{i}" for i in range(11, 20))}
    # Train P2 (B201, 13739) : 4 lignes de la voie du professorat des écoles (L9, L10, F20, F21).
    assert len(etapes) == 27 + 4 and b15 <= {e["ligne_id"] for e in etapes}
    for e in etapes:
        assert e["extrait"] in gm.texte_source(e["page"], gm.Sources.charger_pages()), e["ligne_id"]
        assert (e["statut"], e["relu_par"]) == ("valide", "Matteo"), e["ligne_id"]
        assert ("11812" in e["note"]) == (e["ligne_id"] in b15), e["ligne_id"]


def test_relecture_11546_recopiee():
    refs = gm.ReferencesMetiers.charger()
    # Les 23 mentions de 11546 ; les 21 de la couverture (11782, 11784) sont dans tests/test_couverture_lots12.py.
    d11546 = [x for x in refs.relecture.values() if x["message"] == "11546"]
    # 44 avant le lot 1 éco-gestion ; + 54 mentions relues en 13393 (40 de licence et master, 14 BUT et DCG) ; + 215
    # relues en 13645 (71 BTS du lot L1, 144 mentions de master du lot L2) ; + 91 relues en 13655 (lot L3 : 17 BTS, 54
    # parcours de BUT, 20 mentions de licence ; recopie du lot L4).
    # Train P2 (B225, 13739) : 59 diplômes des formations spécifiques du lot L4.
    assert len(d11546) == 23 and len(refs.relecture) == 98 + 215 + 91 + 59
    assert sum(x["message"] == "13655" for x in refs.relecture.values()) == 91
    assert sum(x["message"] == "13645" for x in refs.relecture.values()) == 215
    assert {(x["statut"], x["relu_par"]) for x in d11546} == {("valide", "Matteo")}
    assert {(x["FOR"], x["statut"], x["relu_par"]) for x in refs.alias.values()} == {
        ("FOR.10455", "valide", "Matteo"), ("FOR.11886", "valide", "Matteo"),
        ("FOR.10998", "valide", "Matteo")}       # MIAGE : relu par Matteo le 07/10 (11784)
    assert {(m, x["statut"]) for (_, m), x in refs.decides.items() if x["message"] == "11546"} == {
        ("met:MET.554", "rejete"), ("met:MET.436", "rejete"), ("met:MET.28", "rejete"), ("met:MET.762", "rejete")}


SORTIS_CATALOGUE_2026 = {
    ("dn:deust:DEUST PRODUCTION CONTROLES ET QUALITE DES PRODUITS DE SANTE", "met:MET.175"),
    ("dn:titre_pro:CHEF DE PROJETS DIGITAUX", "met:MET.422"),
    ("dn:titre_pro:CHEF DE PROJETS DIGITAUX", "met:MET.450"),
    ("dn:titre_pro:CHEF DE PROJETS DIGITAUX", "met:MET.501"),
    ("dn:titre_pro:RESPONSABLE EN LOGISTIQUE AFTRAL", "met:MET.143"),
}


def _base_jouet(catalogue: dict | None, refs) -> sqlite3.Connection:
    """Les seules tables lues par `decisions_sans_objet` : tous les diplômes décidés présents sauf le DEJEPS tennis."""
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE noeud (noeud_id TEXT, type_noeud TEXT)")
    con.execute("CREATE TABLE meta (cle TEXT, valeur TEXT)")
    con.executemany("INSERT INTO noeud VALUES (?, 'diplome_national')",
                    [(d,) for d in {k[0] for k in refs.decides} if d != TENNIS[0]])
    entrees = {"corpus": {}} | ({"catalogue": catalogue} if catalogue else {})
    con.execute("INSERT INTO meta VALUES ('entrees', ?)", (json.dumps(entrees),))
    return con


TENNIS = ("dn:dejeps:DEJEPS SPECIALITE PERFECTIONNEMENT SPORTIF MENTION TENNIS", "met:MET.783")


def test_decision_sans_objet_suit_le_catalogue_de_la_base_pas_l_environnement(monkeypatch):
    """Base du train 1 refusée par ce fichier lancé sans ORIENTIA_CATALOGUE, acceptée par sa passe de contrôle (17/11) :
    le verdict sur une base dépend de la façon dont elle a été construite, lue dans sa meta."""
    refs = gm.ReferencesMetiers.charger()
    assert TENNIS in refs.decides
    avec, sans = _base_jouet({"annee": "2026", "manifeste_sha256": "x"}, refs), _base_jouet(None, refs)
    monkeypatch.delenv("ORIENTIA_CATALOGUE", raising=False)
    assert gm.decisions_sans_objet(avec, refs) == {TENNIS}
    assert gm.decisions_sans_objet(sans, refs) == set()
    # La variable de celui qui relit ne décide plus : posée sur une base construite sans catalogue, rien n'est excusé.
    monkeypatch.setenv("ORIENTIA_CATALOGUE", "2026")
    monkeypatch.setenv("ORIENTIA_CATALOGUE_DIR", "/chemin/absent")
    assert gm.decisions_sans_objet(sans, refs) == set()
    assert gm.decisions_sans_objet(avec, refs) == {TENNIS}


@SANS_BASE
def test_seul_ce_qui_est_relu_est_lisible():
    con = lecture(BASE)
    lus = {(r[0], r[1]) for r in con.execute("SELECT de, metier FROM metier_lu")}
    valides = {(r[0], r[1]) for r in con.execute("SELECT de, vers FROM lien WHERE nature = 'accessible_avec' AND "
                                                  "statut = 'valide'")}
    # 82 avant la couverture ; + 93 relus par 11784 ; + 1 B15 (L8) ; + 48 lot 4 (46 liens validés en 11821, table relue
    # en 11824, et les 2 ajouts du programme national du BUT SD) ; + 3 B16 (L1 à L3, 11869, table C1 C2 en 11874)
    # + 333 liens des mentions éco relues en 13393 (54 mentions, 44 rejets R1), mesure du 22/10 sur 83e045a43393 ;
    # + 37 liens des BUT TC et GACO (R1 ne s'applique pas aux BUT, Matteo, 22/10), mesure du 22/10 sur 3bf1c42f6f27.
    # Relectures 13645 (27/10, base L3 d85f7f1d4d0c) : + 211 liens des 71 BTS relus (339 proposés, 128 rejets R1) et
    # + 590 des 144 mentions de master relues (594, 4 rejets R1) ; les 597 d'avant inchangés.
    # Relecture L3 13655 (recopiée par le lot L4, mesure du 27/10 sur la base L4 a664df8297eb) : + 315 liens des 91 diplômes
    # (397 proposés, 82 rejets R1) ; les 1 398 d'avant inchangés.
    assert lus == valides
    # Relecture P2 (13739, Base P2 (7bcdbbe0b031, 29/10, B246)) : + 110 liens des formations Onisep des spécifiques (B225, onisep_formation_min_requise)
    # et + 1 lien du CRPE vers professeur des écoles (B201, L10).
    # Vague métiers, L3 (Matteo 15603, règle + tirage de 20, 17/11) : + 279 liens licence pro validés (66 rejetés),
    # mesure du 17/11 sur la base VM base_vm4.
    # Catalogue 2026 (train 1) : les diplômes dont toutes les formations sont sorties du catalogue n'ont plus de nœud,
    # donc plus de lien. Mesure du 17/11, base du train 1 989775fc3c26 contre base VM base_vm5 : 2 098 contre 2 103 ;
    # les 5 liens ci-dessous, extraits par docs/metiers/vm/mesures/sortis_catalogue_2026.py, et toutes leurs formations
    # (psup:4387, psup_app:44873, psup_app:48455, 48467, 48572, 49017, 49022) sont dans `ids_sortis` du catalogue 2026.
    sortis = set()
    if (gm.catalogue_de_la_base(con) or {}).get("annee") == "2026":
        assert not SORTIS_CATALOGUE_2026 & lus
        sortis = SORTIS_CATALOGUE_2026
    assert len(lus) == 597 + 211 + 590 + 315 + 110 + 1 + 279 - len(sortis), len(lus)
    assert (gm.ETAPES["m2e_nsi"], "met:MET.51") in lus                   # L8 relue (11812)
    assert ("dn:licence:INFORMATIQUE", "met:MET.554") not in lus          # retiré (R1)
    assert (gm.ETAPES["doctorat"], "met:MET.880") in lus                  # L5 relue (11551)


@SANS_BASE
def test_competences_gardees_en_base_mais_non_montrees():
    con = lecture(BASE)
    assert con.execute("SELECT count(*) FROM fait WHERE indicateur = 'competences_metier'").fetchone()[0] > 0
    assert con.execute("SELECT count(*) FROM fait_metier_lu WHERE indicateur = 'competences_metier'").fetchone()[0] == 0


@SANS_BASE
def test_aucun_salaire_sur_un_metier():
    con = lecture(BASE)
    assert {r[0] for r in con.execute("SELECT DISTINCT f.indicateur FROM fait f JOIN noeud n ON n.noeud_id = "
                                      "f.portee WHERE n.type_noeud = 'metier'")} <= set(gm.INDICATEURS_METIER)


@SANS_BASE
def test_jointure_exacte_master_actuariat():
    con = lecture(BASE)
    preuves = [r[0] for r in con.execute("SELECT preuve FROM lien WHERE de = 'dn:master:ACTUARIAT' AND nature = "
                                         "'accessible_avec'")]
    assert preuves and all("FOR.10201" in p and p.endswith("jointure exacte") for p in preuves)


# ── Outil metiers (v2h), sur copie relue par simulation ──────────────────────────────────────
@pytest.fixture(scope="module")
def outils_relus(tmp_path_factory):
    if not _base_metiers():
        pytest.skip("base métiers non construite (METIERS_BASE)")
    from src.v2.outils import Outils
    c = copie(tmp_path_factory.mktemp("relue"))
    o = Outils(chemin_base=c, conversation=True, fil=True)
    o.activer_metiers()
    return o


def _appel(o, **kw):
    r = o.executer("metiers", kw)
    assert not r.erreur, r.texte
    return r


def test_master_actuariat_donne_actuaire(outils_relus):
    r = _appel(outils_relus, mention="master Actuariat")
    assert "actuaire" in r.meta["metiers"] and mt.LIBELLE_METIERS in r.texte and mt.PRECISION_SENS in r.texte
    assert "compétence" not in r.texte.lower()                            # R2


MIASHS = "master Mathématiques et informatique appliquées aux sciences humaines et sociales - MIASHS"


def test_alias_relu_rend_data_scientist(outils_relus):
    assert any("data scientist" in m for m in _appel(outils_relus, mention=MIASHS).meta["metiers"])


def test_alias_non_relu_cache_les_metiers_miashs(tmp_path):
    if not _base_metiers():
        pytest.skip("base métiers non construite")
    from src.v2.outils import Outils
    c = copie(tmp_path)
    simuler(c, "UPDATE lien SET statut = 'propose', relu_par = NULL, relu_le = NULL WHERE preuve LIKE "
               "'%alias_mention_metier.csv%'")
    o = Outils(chemin_base=c, conversation=True, fil=True)
    o.activer_metiers()
    # Seuls restent les métiers des étapes relues (doctorat vers enseignant-chercheur, L5) : aucun métier Onisep venu
    # de l'alias non relu.
    r = _appel(o, mention=MIASHS)
    assert set(r.meta["metiers_ids"]) <= {"met:MET.880"} and not any("data scientist" in m for m in r.meta["metiers"])


def test_metier_retire_n_est_pas_rendu(outils_relus):
    r = _appel(outils_relus, mention="licence Informatique")
    assert "technicien/ne de maintenance en informatique" not in r.texte and r.meta["nb"] > 0


def test_enseignant_chercheur_seulement_si_l5_est_relue(tmp_path):
    if not _base_metiers():
        pytest.skip("base métiers non construite")
    from src.v2.outils import Outils
    c = copie(tmp_path)
    o = Outils(chemin_base=c, conversation=True, fil=True)
    o.activer_metiers()
    r = _appel(o, mention="master Actuariat")
    assert "Doctorat en mathématiques" in r.texte and "enseignant/e-chercheur" in r.texte
    # Témoin : L5 remise à relire sur une copie, enseignant-chercheur disparaît.
    simuler(c, "UPDATE lien SET statut = 'propose', relu_par = NULL, relu_le = NULL WHERE vers = 'met:MET.880'")
    o = Outils(chemin_base=c, conversation=True, fil=True)
    o.activer_metiers()
    assert "enseignant/e-chercheur" not in _appel(o, mention="master Actuariat").texte


def test_licence_maths_passe_par_les_masters_et_le_concours(outils_relus):
    # v0.4 : la chaîne licence -> masters -> métiers et licence -> concours -> M2E -> métier reste ; les extraits
    # officiels des étapes passent au sens métier vers parcours (la sortie faisait 6 094 caractères).
    r = _appel(outils_relus, mention="licence Mathématiques")
    assert mt.LIBELLE_APRES_MASTER.format(mention="Actuariat") in r.texte
    # v0.5 : l'étape dit sa source (M4) et la voie reliée (M1), suivie de la mise en garde du contrat 5.2 (M2).
    assert ("Étape possible (selon devenirenseignant.gouv.fr) : Concours externe du CAPES, section mathématiques ; puis "
            "Master M2E, mention Professeur du second degré ; puis métier : professeur/e de maths ou de physique-chimie "
            "(voie reliée : celle des mathématiques seulement).") in r.texte
    # 4 632 caractères depuis les lots 1-2 (masters Informatique et Cybersécurité compatibles, métiers relus en 11784 ;
    # moins de 3 500 avant) ; mesurée au rebanc du 07/10 soir et rapportée (B10). Le plafond reste sous la sortie de 6 094
    # caractères que la v0.4 avait jugée trop longue.
    # Train P1 (B219) : 5 396 caractères sur la base L3 (d85f7f1d4d0c, mesuré le 27/10 ; métiers des masters relus en
    # 13645). Plafond relevé à 5 500, toujours sous les 6 094 que la v0.4 jugeait trop longs : décision de Claudette 2
    # à confirmer par Jarvis (BACKLOG B232), l'autre voie étant de couper la liste (un changement de sortie).
    assert "met:MET.85" in r.meta["metiers_ids"] and len(r.texte) < 5500
    assert "accessible à bac+3" in _appel(outils_relus, metier="professeur/e de maths ou de physique-chimie").texte


def test_prof_de_maths_par_les_etapes(outils_relus):
    r = _appel(outils_relus, metier="professeur de maths ou de physique-chimie")
    assert r.meta["metiers_ids"] == ["met:MET.85"]
    for attendu in ("Concours externe du CAPES", "Master M2E", "sessions 2026 et 2027", "jusqu'en 2027"):
        assert attendu in r.texte, attendu


def test_actuaire_vers_master_et_licences_compatibles(outils_relus):
    r = _appel(outils_relus, metier="actuaire")
    # v0.5 (G1) : bloc Onisep, puis bloc MESR des licences compatibles, chaque libellé entre guillemets.
    assert "- master « Actuariat » :" in r.texte and mt.BLOC_COMPAT in r.texte


def test_mention_avec_for_sans_metier_le_dit(outils_relus):
    # Brut du 15/09/2026 : MPCI et Sciences biomédicales ont une FOR et aucun métier (Gestion en avait aucun au cache
    # du 14/06, et en a 6 au 15/09 : la prémisse de la phase A ne tenait plus, vu au premier passage de ce test).
    con = outils_relus.base.con
    assert con.execute("SELECT valeur FROM identifiant WHERE noeud_id = 'dn:licence:MATHEMATIQUES PHYSIQUE CHIMIE "
                       "INFORMATIQUE' AND systeme = 'onisep_for'").fetchone()[0] == "FOR.10314"
    r = _appel(outils_relus, mention="licence Mathématiques, physique, chimie, informatique")
    assert mt.SANS_METIER_DIRECT in r.texte and mt.LIBELLE_APRES_MASTER.split(" {")[0] in r.texte


def test_fiche_hors_fil_refus_explicite(outils_relus):
    # Depuis le lot 4, les 985 BTS de la base sont reliés (SIO, CIEL, santé ; mesure du 08/10 sur f33ec6d7e1e8) : le
    # témoin est le premier BUT sans aucun diplôme lu (30 BUT hors informatique).
    con = outils_relus.base.con
    hors = next(f["id"] for f in outils_relus.index if f["type"] == "but" and not con.execute(
        "SELECT 1 FROM lien_lu WHERE de = ? AND nature = 'releve_de'", (f["id"],)).fetchone())
    r = _appel(outils_relus, id=hors)
    assert mt.pas_relie(con) in r.texte and r.meta["nb"] == 0


def test_metier_hors_fil_refus_explicite(outils_relus):
    # « infirmier » est relié depuis la couverture (11784) ; le témoin est un métier en base sans aucun lien lu, relevé
    # par requête (assistant/e commercial/e, retiré par R1 le 05/10).
    (nom,) = outils_relus.base.con.execute(
        "SELECT libelle FROM noeud WHERE type_noeud = 'metier' AND noeud_id NOT IN (SELECT metier FROM metier_lu) "
        "ORDER BY noeud_id LIMIT 1").fetchone()
    r = _appel(outils_relus, metier=nom)
    assert "n'est relié à aucune formation dans les sources de Clairière" in r.texte and r.meta["nb"] == 0   # P2, B225


def test_aucun_montant_pour_un_metier(outils_relus):
    r = _appel(outils_relus, metier="statisticien")
    assert mt.SANS_SALAIRE in r.texte and "€" not in r.texte


def test_deux_entrees_refusees(outils_relus):
    r = outils_relus.executer("metiers", {"metier": "actuaire", "mention": "master Actuariat"})
    assert r.erreur == "filtre_invalide"


@SANS_BASE
def test_v2h_refuse_une_base_sans_vues_metiers(tmp_path):
    from src.v2.outils import Outils
    c = copie(tmp_path)
    with sqlite3.connect(c) as con:
        con.execute("DROP VIEW metier_lu")
    o = Outils(chemin_base=c, conversation=True, fil=True)
    with pytest.raises(ValueError, match="vues métiers"):
        o.activer_metiers()


# ── C5 et catalogue ──────────────────────────────────────────────────────────────────────────
LEX = {"ACTUAIRE": ("met:MET.1", "actuaire"), "STATISTICIEN": ("met:MET.2", "statisticien/ne")}


def test_c5_releve_un_metier_non_adosse_et_pas_un_adosse():
    texte = "Tu pourrais devenir actuaire. Le métier de statisticien est aussi possible."
    fautes = vf.metiers_non_adosses(texte, LEX, {"met:MET.2"})
    assert [x["metier"] for x in fautes] == ["actuaire"]


def test_c5_formulation_interdite():
    assert vf.formulations_interdites("Les diplômés deviennent actuaire dans 80 % des cas.", LEX)
    assert not vf.formulations_interdites("Le métier d'actuaire est accessible avec ce diplôme, selon l'Onisep.", LEX)


def test_sabotage_metier_laisse_passer_fait_rougir(monkeypatch):
    texte = "Les diplômés deviennent actuaire."
    assert vf.metiers_non_adosses(texte, LEX, set()) and vf.formulations_interdites(texte, LEX)
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "metier_laisse_passer")
    assert not vf.metiers_non_adosses(texte, LEX, set()) and not vf.formulations_interdites(texte, LEX)


def test_catalogue_v2g_inchange_et_v2h_ajoute_metiers_a_la_fin():
    from src.v2.outils import catalogue
    empreinte = lambda c: hashlib.sha256(json.dumps(c, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:12]  # noqa: E731
    # Empreintes mesurées sur origin/main (785a1bf8) le 05/10/2026, avant le code de la v2h. Train P1 (B180) : la seule
    # différence est l'énumération des domaines (17 clés lues dans perimetre.json au lieu de 12) ; remise aux 12 clés
    # d'avant, chaque catalogue redonne son empreinte du 05/10 (mesuré le 27/10).
    from typing import get_args

    from src.v2.outils import DomaineCle
    avant = ["arts", "droit", "eco_gestion", "info", "ingenieur", "lettres_com", "maths", "physique_chimie", "sante",
             "sciences_humaines", "sport", "vie"]
    neuves = sorted(get_args(DomaineCle))

    def douze(x):
        if isinstance(x, dict):
            return {k: douze(v) for k, v in x.items()}
        if isinstance(x, list):
            return avant if x == neuves else [douze(v) for v in x]
        return x
    assert len(neuves) == 17 and set(avant) < set(neuves)
    assert empreinte(douze(catalogue(False, True, True))) == "301c1153384e"
    assert empreinte(douze(catalogue(False, False, True))) == "9730b8e21ba0"
    assert empreinte(douze(catalogue(True, True, True))) == "e8aff404c622"
    assert empreinte(catalogue(True, True, True)) == "21a0c97c328c"
    v2h = catalogue(False, True, True, True)
    assert v2h[:-1] == catalogue(False, True, True) and v2h[-1]["function"]["name"] == "metiers"


def test_api_v2h_fabrique_metiers_et_garde_ses_empreintes(monkeypatch):
    from src.api import v2 as sv2

    class OutilsMetiers:
        conversation, fil, metiers_actif = True, True, True

    monkeypatch.setenv("MISTRAL_API_KEY", "test")
    monkeypatch.setattr(sv2, "VERSION", "v2h")
    _, pipeline = sv2.fabrique_mistral(OutilsMetiers())()
    assert pipeline.metiers and pipeline.fil and pipeline.catalogue[-1]["function"]["name"] == "metiers"
    # B1 (ordre 2026-10-07-1423) : la v2h exige le code de la prod (1bcaad534375), que ce dépôt ne porte plus.
    assert sv2.attendu() is sv2.ATTENDU_V2H and sv2.ATTENDU_V2H["src_v2_sha"] == "1bcaad534375" != sv2.sha_src_v2()
    monkeypatch.setattr(sv2, "VERSION", "v2i")    # lot v2 : la v2i exige le code de la prod v1.1-fiches
    assert sv2.attendu() is sv2.ATTENDU_V2I and sv2.ATTENDU_V2I["src_v2_sha"] == "43f463190956" != sv2.sha_src_v2()
    monkeypatch.setattr(sv2, "VERSION", "v2j")    # v2k (12358) : la v2j exige le code de son banc du 13/10
    assert sv2.attendu() is sv2.ATTENDU_V2J and sv2.ATTENDU_V2J["src_v2_sha"] == "20043fb9764f" != sv2.sha_src_v2()
    monkeypatch.setattr(sv2, "VERSION", "v2k")    # v2l (12368) : la v2k exige le code de son banc du 13/10
    assert sv2.attendu() is sv2.ATTENDU_V2K and sv2.ATTENDU_V2K["src_v2_sha"] == "d590950cd67d" != sv2.sha_src_v2()
    monkeypatch.setattr(sv2, "VERSION", "v2l")    # v2p : la v2l exige le code de son banc du 13/10
    assert sv2.attendu() is sv2.ATTENDU_V2L and sv2.ATTENDU_V2L["src_v2_sha"] == "d10e3f72768e" != sv2.sha_src_v2()
    monkeypatch.setattr(sv2, "VERSION", "v2p")    # v2r (train P1) : la v2p exige le code de la prod du 26/10
    assert sv2.attendu() is sv2.ATTENDU_V2P and sv2.ATTENDU_V2P["src_v2_sha"] == "1fdc4860dbb1" != sv2.sha_src_v2()
    monkeypatch.setattr(sv2, "VERSION", "v2r")    # v2s (train P2) : la v2r exige le code de la prod du 28/10
    assert sv2.attendu() is sv2.ATTENDU_V2R and sv2.ATTENDU_V2R["src_v2_sha"] == "bcfb243c8b67" != sv2.sha_src_v2()
    monkeypatch.setattr(sv2, "VERSION", "v2s")    # v2t (lot Dauphine) : la v2s exige le code de la prod du 29/10
    assert sv2.attendu() is sv2.ATTENDU_V2S and sv2.ATTENDU_V2S["src_v2_sha"] == "6bc4f7b1fc4a" != sv2.sha_src_v2()
    monkeypatch.setattr(sv2, "VERSION", "v2t")    # v2v (vérificateur, 02/11) : la v2t exige le code de la prod du 30/10
    assert sv2.attendu() is sv2.ATTENDU_V2T and sv2.ATTENDU_V2T["src_v2_sha"] == "f9853139b994" != sv2.sha_src_v2()
    monkeypatch.setattr(sv2, "VERSION", "v2v")    # v2w (mémoire de l'élève) : la v2v exige le code de main avec B415 (#331)
    assert sv2.attendu() is sv2.ATTENDU_V2V and sv2.ATTENDU_V2V["src_v2_sha"] == "9cf685c8525a" != sv2.sha_src_v2()
    monkeypatch.setattr(sv2, "VERSION", "v2w")    # v2x (consigne v12) : la v2w exige le code de main du 30/11 (#368)
    assert sv2.attendu() is sv2.ATTENDU_V2W and sv2.ATTENDU_V2W["src_v2_sha"] == "cc1b698171e1" != sv2.sha_src_v2()
    monkeypatch.setattr(sv2, "VERSION", "v2x")
    assert sv2.attendu() is sv2.ATTENDU_V2X and sv2.ATTENDU_V2X["src_v2_sha"] == sv2.sha_src_v2()
    monkeypatch.setattr(sv2, "VERSION", "v2g")
    _, pipeline = sv2.fabrique_mistral(OutilsMetiers())()
    assert not pipeline.metiers and not any(t["function"]["name"] == "metiers" for t in pipeline.catalogue)
    assert sv2.attendu() is sv2.ATTENDU_V2G


# ── v0.4 (ordre 2026-10-05-1805) : table des noms, résolution, fausse absence, attribution ─────────────────────────
BANC_0510 = RACINE / "results/demo/2026-10-05-metiers"


def test_formes_nom_derivees_de_la_source_seulement():
    assert mt.formes_nom("data scientist (experte en mégadonnées)") == {
        "DATA SCIENTIST EXPERTE EN MEGADONNEES", "DATA SCIENTIST"}
    assert mt.formes_nom("statisticien/ne") == {"STATISTICIEN NE", "STATISTICIEN"}
    assert "GESTIONNAIRE ACTIF" not in mt.formes_nom("gestionnaire actif/passif")       # « /passif » n'est pas un féminin
    assert "PROFESSEUR DE MATHEMATIQUES" not in set().union(*mt.noms_fiche(
        {"nom_metier": "professeur/e de maths ou de physique-chimie",
         "libelle_masculin": "professeur de maths ou de physique-chimie",
         "libelle_feminin": "professeure de mathématiques ou de physique-chimie",
         "synonymes": ["enseignant/e en mathématiques"]}))


def test_table_resout_un_nom_porte_par_une_seule_fiche_et_liste_les_autres():
    t = mt.TableNoms(libelle={"met:MET.880": "enseignant/e-chercheur/euse", "met:MET.512": "data scientist"},
                     porteurs={"CHERCHEUR": {"met:MET.880"}, "ENSEIGNANT CHERCHEUR": {"met:MET.880"},
                               "DATA SCIENTIST": {"met:MET.512"}},
                     propres={"ENSEIGNANT CHERCHEUR": {"met:MET.880"}},
                     autres={"CHERCHEUR": {"MET.7858": ("pharmacien/ne chercheur/euse", False)},
                             "ENSEIGNANT CHERCHEUR": {"MET.699": ("chercheur/euse en biologie", False)}})
    assert t.resoudre("data scientist") == ("un", ["met:MET.512"])
    assert t.resoudre("chercheur") == ("plusieurs", ["met:MET.880", "MET.7858"])        # jamais tranché en silence
    assert t.resoudre("enseignant-chercheur") == ("un", ["met:MET.880"])                # nom propre d'une seule fiche
    assert t.resoudre("mathématicien") == ("aucun", [])
    assert set(mt.lexique(None, t)) == {"ENSEIGNANT CHERCHEUR", "DATA SCIENTIST"}         # C5 : formes résolues seulement


@SANS_BASE
def test_noms_de_la_base_egaux_a_ceux_du_brut():
    attendus = gm.noms_metiers(gm.fiches_brutes(), gm.ReferencesMetiers.charger().noms)
    con = lecture(BASE)
    lus = {n.removeprefix("met:"): json.loads(a) for n, a in con.execute(
        "SELECT noeud_id, attributs_json FROM noeud WHERE type_noeud = 'metier'")}
    assert lus and all({k: a.get(k) for k in attendus[m]} == attendus[m] for m, a in lus.items())
    assert {"PROF DE MATHS", "PROFESSEUR DE MATHS", "PROFESSEUR DE MATHEMATIQUES"} <= set(lus["MET.85"]["noms"])


def test_data_scientist_trouve_et_chercheur_liste_ses_fiches(outils_relus):
    r = _appel(outils_relus, metier="data scientist")
    assert r.meta["metiers_ids"] == ["met:MET.512"] and "master « Science des données »" in r.texte
    r = _appel(outils_relus, metier="chercheur")
    assert r.meta["nb"] == 0 and mt.PLUSIEURS_FICHES.format(metier="chercheur").split(";")[0] in r.texte
    # Train P2 (B269) : textes internes sans « relié » ni « base ».
    assert ("enseignant/e-chercheur/euse : des formations y mènent dans les sources de Clairière" in r.texte
            and "aucune formation dans les sources de Clairière pour ce métier" in r.texte)


def test_nom_non_exact_propose_la_fiche_sans_la_choisir(outils_relus):
    # « professeur de mathématiques » est relu depuis 11562 (résolu) ; « professeure de maths » reste non exact.
    assert _appel(outils_relus, metier="professeur de mathématiques").meta["metiers_ids"] == ["met:MET.85"]
    r = _appel(outils_relus, metier="professeure de maths")
    assert r.meta["nb"] == 0 and r.meta["candidats"] == ["professeur/e de maths ou de physique-chimie"]
    assert mt.RAPPELER in r.texte


def test_doctorat_part_de_masters_pas_de_licences(outils_relus):
    r = _appel(outils_relus, metier="enseignant-chercheur")
    # Mesuré le 27/10 sur la base L3 (d85f7f1d4d0c), train P1 (B219) : 17 mentions de master reliées (8 sur la v2p ; masters neufs du lot L2 relus en 13645).
    assert "un master (17 mentions de master" in r.texte and "une licence" not in r.texte
    assert "qualifiés aux fonctions de maître de conférences" in r.texte                # extrait L5 relu


def test_meta_porte_attribution_et_sens(outils_relus):
    r = _appel(outils_relus, mention="master Actuariat")
    assert r.meta["attributions"]["onisep_ideo_fiches_metiers"].startswith("Source des métiers cités : Onisep")
    assert r.meta["sens"] == [mt.PRECISION_SENS] and "met:MET.861" in r.meta["minimale"]
    assert _appel(outils_relus, metier="enseignant-chercheur").meta["sens"] == []     # étape, pas un lien de l'Onisep


def _tour_0510(passe: int, qid: str) -> tuple[str, set[str]]:
    r = json.loads((BANC_0510 / f"reponses_v2h_passe{passe}.json").read_text(encoding="utf-8"))
    conv = next(c for c in r["conversations"] if c["id"] == qid)
    ev = conv["tours"][0]["evenements"]
    return next(x["content"] for x in ev if x["type"] == "token"), set(ev[-1]["metiers"]["metiers_rendus"])


@SANS_BASE
def test_temoin_reel_q5_passe2_fait_rougir_c5_et_le_sabotage_l_aveugle(monkeypatch):
    """Témoin du banc du 05/10 (lu par Claudette et Jarvis) : « data scientist » cité sans adossement, et dit absent."""
    texte, _ = _tour_0510(2, "Q5")
    rendus = {"met:MET.461"}                                       # statisticien/ne, seul métier rendu dans ce tour
    lex = mt.lexique(lecture(BASE))
    assert "met:MET.512" in {x["noeud"] for x in vf.metiers_non_adosses(texte, lex, rendus)}
    assert any("data scientist" in x["phrase"] for x in vf.fausses_absences(texte, lex))
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "noms_libelles_seuls")
    lex = mt.lexique(lecture(BASE))
    assert "met:MET.512" not in {x["noeud"] for x in vf.metiers_non_adosses(texte, lex, rendus)}


def test_attribution_et_formation_suffisante():
    onisep = {"met:MET.1": ["onisep_ideo_fiches_metiers"]}               # v0.5 : portée de la phrase (contrat 14, G4)
    assert vf.attribution_portee(vf.AnalyseC5("Tu peux viser actuaire.", LEX), onisep, set())
    assert not vf.attribution_portee(vf.AnalyseC5("Selon l'Onisep, tu peux viser actuaire.", LEX), onisep, set())
    assert vf.formulations_interdites("Ce master est une formation suffisante pour devenir actuaire.", LEX)
    assert vf.fausses_absences("Le métier d'actuaire n'est pas relié dans ma base.", LEX)
    assert not vf.fausses_absences("Le métier d'actuaire est accessible avec ce diplôme, selon l'Onisep.", LEX)


# ── Pipeline v2h (v0.4) : réécriture puis mécanisme, sur un modèle simulé ───────────────────────────────────────
def _pipeline_v2h(outils, reponses):
    from types import SimpleNamespace

    from src.v2.pipeline import Pipeline

    def msg(texte="", appels=()):
        calls = [SimpleNamespace(id=f"c{i}", function=SimpleNamespace(name=n, arguments=json.dumps(a)))
                 for i, (n, a) in enumerate(appels)]
        return SimpleNamespace(model="zai-glm-5-3", choices=[SimpleNamespace(
            message=SimpleNamespace(content=texte, tool_calls=calls or None), finish_reason="stop")])

    class Modele:
        def __init__(self):
            self.reponses, self.recus, self.chat = [msg(*r) if isinstance(r, tuple) else msg(r) for r in reponses], [], self

        def complete(self, **kw):
            self.recus.append(kw)
            return self.reponses.pop(0)

    class Filtre:
        def classify(self, message, history=None):
            return SimpleNamespace(label="in_scope", via="faux", reason="test", pre_written_response=None)

    m = Modele()
    return Pipeline(m, outils=outils, classifieur=Filtre(), echeance_s=None, prompt="v2", fil=True, metiers=True), m


def test_pipeline_fausse_absence_reecrite_puis_retiree(outils_relus):
    from src.v2.pipeline import EtatConversation
    faux = ("Selon l'Onisep, le statisticien/ne est accessible après un master. "
            "« Data scientist » exactement n'est pas relié dans ma base.")
    p, m = _pipeline_v2h(outils_relus, [("", [("metiers", {"metier": "statisticien"})]), faux, faux])
    r = p.repondre("Data scientist après une licence MIASHS ?", EtatConversation())
    consigne = m.recus[2]["messages"][-1]["content"]
    assert "alors qu'il y est" in consigne and "ne viennent d'aucun résultat" in consigne
    assert "Data scientist" not in r["reponse"] and "statisticien" in r["reponse"]
    assert r["trace"]["c5_declenche"] and r["trace"]["garantie_metiers"]


def test_pipeline_attribution_reecrite_puis_ajoutee_par_l_outil(outils_relus):
    from src.v2.pipeline import EtatConversation
    sans = "Tu peux viser le métier d'actuaire."   # sans « master Actuariat » : C4 ne s'en mêle pas
    # v0.5 (décision de Jarvis du 06/10) : une source omise ne déclenche plus de réécriture ; le code l'ajoute.
    p, m = _pipeline_v2h(outils_relus, [("", [("metiers", {"mention": "master Actuariat"})]), sans])
    r = p.repondre("Quels métiers après un master Actuariat ?", EtatConversation())
    assert len(m.recus) == 2 and len(r["trace"]["brouillons"]) == 1
    assert r["reponse"].startswith(sans) and "Source des métiers cités : Onisep" in r["reponse"]
    assert mt.PRECISION_SENS in r["reponse"] and r["trace"]["attribution_ajoutee"] and r["trace"]["garantie_metiers"]


def test_pipeline_attribution_presente_sans_reecriture(outils_relus):
    from src.v2.pipeline import EtatConversation
    bon = "Selon l'Onisep, ce diplôme est la formation minimale pour exercer le métier d'actuaire."
    p, m = _pipeline_v2h(outils_relus, [("", [("metiers", {"mention": "master Actuariat"})]), bon])
    r = p.repondre("Quels métiers après un master Actuariat ?", EtatConversation())
    assert len(m.recus) == 2 and not r["trace"]["c5_declenche"] and "attribution_ajoutee" not in r["trace"]


# ── v0.4 bis (Matteo 11562) : sens sur toute la réponse, phrase de sens par mécanisme, noms relus ──────────────────
CIBLE = RACINE / "results/demo/2026-10-05-metiers-cible"


def _tour_cible(passe: int, qid: str) -> str:
    r = json.loads((CIBLE / f"reponses_v2h_passe{passe}.json").read_text(encoding="utf-8"))
    ev = next(c for c in r["conversations"] if c["id"] == qid)["tours"][0]["evenements"]
    return next(x["content"] for x in ev if x["type"] == "token")


def _sans_ajout(texte: str) -> str:
    """Le brouillon du modèle, sans l'attribution que le code v0.4 avait ajoutée en fin de réponse."""
    return texte.split("\n\nSource des métiers cités :")[0]


@SANS_BASE
def test_temoin_q3_passe3_suffisante_vue_hors_de_la_phrase_qui_nomme(monkeypatch):
    lex = mt.lexique(lecture(BASE))
    texte = _sans_ajout(_tour_cible(3, "Q3"))
    fautes = vf.formulations_interdites(texte, lex)
    assert any("formation suffisante" in x["phrase"] for x in fautes)
    assert not any(x["noeud"] == "" for x in fautes)
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "metier_laisse_passer")
    assert not vf.formulations_interdites(texte, lex)


@SANS_BASE
def test_temoin_q3_passe1_sans_phrase_de_sens():
    lex = mt.lexique(lecture(BASE))
    tous = {n for n, _ in lex.values()}
    assert vf.sens_portee(vf.AnalyseC5(_tour_cible(1, "Q3"), lex), tous, False)
    assert not vf.sens_portee(vf.AnalyseC5("Selon l'Onisep, ce master est la formation minimale pour exercer le métier "
                                           "d'actuaire.", lex), tous, False)


def test_pourcentage_d_insertion_hors_phrase_du_metier_reste_permis():
    texte = "Le métier d'actuaire est accessible avec ce diplôme, selon l'Onisep. 85 % des diplômés sont en emploi."
    assert not vf.formulations_interdites(texte, LEX)
    assert vf.formulations_interdites("85 % des diplômés deviennent actuaire.", LEX)


@SANS_BASE
def test_noms_relus_du_professeur_de_maths_vus_par_c5():
    lex = mt.lexique(lecture(BASE))
    for nom in ("prof de maths", "professeur de maths", "professeur de mathématiques"):
        assert {x["noeud"] for x in vf.metiers_nommes(f"Tu veux devenir {nom} au lycée.", lex)} == {"met:MET.85"}, nom


def test_nom_non_relu_n_entre_pas():
    fiches = {"MET.85": {"nom_metier": "professeur/e de maths ou de physique-chimie", "libelle_masculin": None,
                         "libelle_feminin": None, "synonymes": []}}
    ligne = {"metier": "met:MET.85", "nom": "prof de maths", "statut": "propose"}
    assert "PROF DE MATHS" not in gm.noms_metiers(fiches, [ligne])["MET.85"]["noms"]
    assert "PROF DE MATHS" in gm.noms_metiers(fiches, [{**ligne, "statut": "valide"}])["MET.85"]["noms"]
    with pytest.raises(ValueError, match="pas une fiche"):
        gm.noms_metiers(fiches, [{**ligne, "metier": "met:MET.999"}])


def test_pipeline_suffisante_retiree_et_sens_ajoute_jamais_les_deux(outils_relus):
    from src.v2.pipeline import EtatConversation
    brouillon = _sans_ajout(_tour_cible(3, "Q3"))
    p, m = _pipeline_v2h(outils_relus, [("", [("metiers", {"mention": "master Mathématiques appliquées, statistique"})]),
                                         brouillon, brouillon])
    r = p.repondre("Quels métiers après un master Mathématiques appliquées, statistique ?", EtatConversation())
    # v0.5 (table R2, Jarvis 06/10) : « formation suffisante » est remplacée par le code (T2) avant les contrôles ; la
    # consigne ne porte plus que ce qui reste faux (« mène vers » le métier), et la réponse ne porte jamais les deux.
    assert any(s["regle"] == "T2" for s in r["trace"]["substitutions_r2"])
    assert "formation suffisante" not in m.recus[2]["messages"][-1]["content"]
    # Jamais « suffisante » ; « formation minimale » peut paraître deux fois (la phrase substituée, après les listes, et la
    # phrase de sens que le code ajoute pour les lignes de liste qui ne l'ont pas dans leur portée).
    assert "suffisante" not in r["reponse"] and r["reponse"].count("formation minimale") >= 1
    assert r["trace"]["garantie_metiers"]


def test_pipeline_sens_ajoute_quand_seule_la_phrase_de_sens_manque(outils_relus):
    from src.v2.pipeline import EtatConversation
    texte = _tour_cible(1, "Q3")          # Onisep cité, phrase de sens absente
    # v0.5 (décision de Jarvis du 06/10) : un sens omis ne déclenche plus de réécriture ; le code l'ajoute.
    p, m = _pipeline_v2h(outils_relus, [("", [("metiers", {"mention": "master Mathématiques appliquées, statistique"})]),
                                         texte])
    r = p.repondre("Quels métiers après un master Mathématiques appliquées, statistique ?", EtatConversation())
    assert len(m.recus) == 2
    assert r["trace"]["sens_ajoute"] and mt.PRECISION_SENS in r["reponse"] and "attribution_ajoutee" not in r["trace"]


# ── v0.4 ter (Matteo 11567) : l'attribution suit la source réelle du lien rendu ─────────────────────────────────────
CIBLE2 = RACINE / "results/demo/2026-10-05-metiers-cible2"


def _tour_cible2(passe: int, qid: str) -> str:
    r = json.loads((CIBLE2 / f"reponses_v2h_passe{passe}.json").read_text(encoding="utf-8"))
    ev = next(c for c in r["conversations"] if c["id"] == qid)["tours"][0]["evenements"]
    return next(x["content"] for x in ev if x["type"] == "token")


def test_sources_des_liens_rendus(outils_relus):
    r = _appel(outils_relus, metier="professeur de mathématiques")
    assert r.meta["sources_metiers"] == {"met:MET.85": ["devenirenseignant_2026"]} and r.meta["minimale"] == []
    assert r.meta["sens"] == [] and "onisep_ideo_fiches_metiers" not in r.meta["attributions"]
    # v0.5 (M4) : la phrase générale « ces étapes ne viennent pas de lui » était fausse ; chaque étape dit sa source et
    # la voie d'accès de la fiche Onisep est rendue sous la sienne.
    assert "ne viennent pas de lui" not in r.texte and "Accès par étapes, selon devenirenseignant.gouv.fr" in r.texte
    assert mt.BLOC_VOIE in r.texte
    r = _appel(outils_relus, metier="enseignant-chercheur")       # étape de l'arrêté, extrait d'accès de la fiche Onisep
    assert r.meta["sources_metiers"] == {"met:MET.880": ["arrete_doctorat_2016", "onisep_ideo_fiches_metiers"]}
    assert r.meta["minimale"] == []
    r = _appel(outils_relus, mention="licence Mathématiques")
    assert r.meta["sources_metiers"]["met:MET.85"] == ["devenirenseignant_2026"] and "met:MET.85" not in r.meta["minimale"]
    assert r.meta["sources_metiers"]["met:MET.861"] == ["onisep_ideo_fiches_metiers"] and "met:MET.861" in r.meta["minimale"]


def _etat_apres(outils, appels):
    """État de conversation après des appels réels, par le chemin de la boucle (`noter_resultat`, v0.5)."""
    from src.v2.pipeline import EtatConversation, noter_resultat
    etat = EtatConversation()
    for nom, args in appels:
        noter_resultat(nom, outils.executer(nom, args, etat), etat, fil=True, metiers=True)
    return etat


def _fautives(outils, texte, etat):
    a = vf.AnalyseC5(texte, outils.lexique_metiers, outils.lexique_diplomes)
    return (vf.sens_hors_onisep(a, set(etat.metiers_minimale), set(etat.metiers_rendus))
            + vf.attributions_v05(a, etat.metiers_couples, etat.metiers_textes, set(etat.metiers_minimale)))


def test_temoins_rejeu_q4_attribution_fautive(outils_relus, monkeypatch):
    # v0.5 (M4) : l'attribution suit ce que chaque source a dit dans la conversation. La voie d'accès de la fiche
    # Onisep MET.85, désormais rendue, décrit le concours et le M2E : « selon l'Onisep, les étapes » n'est fautif que si
    # rien de l'Onisep sur ces étapes n'a été rendu.
    prof = _etat_apres(outils_relus, [("metiers", {"metier": "professeur de mathématiques"})])
    p2 = _fautives(outils_relus, _tour_cible2(2, "Q4"), prof)
    assert any("formation minimale" in x["phrase"] for x in p2)          # M2E, lien du ministère : pas « minimale »
    etapes = "Selon l'Onisep, les étapes d'accès sont les suivantes :\n1. Le CAPES en fin de L3\n2. Le master M2E"
    assert not _fautives(outils_relus, etapes, prof)
    licence = _etat_apres(outils_relus, [("metiers", {"mention": "licence Mathématiques"})])
    assert {x["terme"] for x in _fautives(outils_relus, etapes, licence)} >= {"CAPES", "M2E"} - {"M2E"}
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "metier_laisse_passer")
    assert not _fautives(outils_relus, _tour_cible2(2, "Q4"), prof)


def test_attribution_par_source():
    # v0.5 (G4) : la source se cherche dans la portée de la phrase qui nomme le métier.
    lex = {"PROFESSEUR DE MATHS": ("met:MET.85", "professeur/e de maths ou de physique-chimie"),
           "ACTUAIRE": ("met:MET.861", "actuaire")}
    sources = {"met:MET.85": ["devenirenseignant_2026"], "met:MET.861": ["onisep_ideo_fiches_metiers"]}

    def faute(texte):
        return vf.attribution_portee(vf.AnalyseC5(texte, lex), sources, set())
    assert faute("Selon l'Onisep, professeur de maths, c'est bac+5.")
    assert not faute("Professeur de maths : CAPES puis M2E (devenirenseignant.gouv.fr).")
    assert faute("Actuaire, selon le ministère.")
    assert not faute("Actuaire, selon l'Onisep.")


def test_pipeline_q4_attribution_fautive_reecrite_puis_retiree(outils_relus):
    from src.v2.pipeline import EtatConversation
    brouillon = _tour_cible2(2, "Q4")
    p, m = _pipeline_v2h(outils_relus, [("", [("metiers", {"metier": "professeur de mathématiques"})]),
                                         brouillon, brouillon])
    r = p.repondre("Je veux être prof de maths au lycée, je fais quoi ?", EtatConversation())
    assert "autre source" in m.recus[2]["messages"][-1]["content"]
    assert "cité comme la formation minimale" not in r["reponse"] and r["trace"]["garantie_metiers"]
    assert "Selon l'Onisep" not in r["reponse"] or "formation minimale" not in r["reponse"]


# ── v0.4 ter (choix B de Jarvis) : C5 voit un métier placé après « parcours » ──────────────────────────────────────
@SANS_BASE
def test_c5_voit_le_metier_apres_le_mot_parcours():
    lex = mt.lexique(lecture(BASE))
    assert not any("PARCOURS" in k for k in lex)
    reelle = "## Le parcours pour devenir prof de maths au lycée"        # requête Q4 du 05/10, reponse_q4.json
    assert {x["noeud"] for x in vf.metiers_nommes(reelle, lex)} == {"met:MET.85"}
    assert vf._norme(reelle) == "LE"                                     # la coupure qui rendait C5 aveugle
    # Témoin négatif : « parcours » seul, ou un parcours de licence, ne nomme aucun métier.
    assert not vf.metiers_nommes("Le parcours « enseignant » d'une licence prépare aux concours.", lex)
