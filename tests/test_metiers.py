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
    "metier_salaire": "T-METIER-SANS-SALAIRE",
    "metier_source_fermee": "T-METIER-LICENCE",
    "metier_statut_expose": "T-METIER-STATUT",
    "metier_decision_orpheline": "T-METIER-DECIDE",
    "etape_extrait_paraphrase": "T-ETAPE-EXTRAIT",
    "etape_transition_echue": "T-ETAPE-PERIODE",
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


@SANS_BASE
@pytest.mark.parametrize("nom", sorted(CIBLES))
def test_sabotage_rougit_sa_cible(nom, tmp_path):
    c = copie(tmp_path)
    with sqlite3.connect(c) as con:
        assert CIBLES[nom] not in gm.controler(con)
        gd.saboter(con, nom)
        assert CIBLES[nom] in gm.controler(con), f"{nom} n'a pas fait rougir {CIBLES[nom]}"


def test_page_alteree_refusee(monkeypatch):
    gm.Sources.charger_pages()
    monkeypatch.setenv("ORIENTIA_SABOTAGE_SOCLE", "metier_brut_altere")
    with pytest.raises(ValueError, match="T-SOURCE"):
        gm.Sources.charger_pages()


def test_extraits_releves_se_relisent_dans_leur_page():
    etapes = gm.ReferencesMetiers.charger().etapes
    assert len(etapes) == 15
    for e in etapes:
        assert e["extrait"] in gm.texte_source(e["page"], gm.Sources.charger_pages()), e["ligne_id"]
        attendu = ("valide", "Matteo")
        assert (e["statut"], e["relu_par"]) == attendu, e["ligne_id"]


def test_relecture_11546_recopiee():
    refs = gm.ReferencesMetiers.charger()
    assert len(refs.relecture) == 23
    assert {(x["statut"], x["relu_par"], x["message"]) for x in refs.relecture.values()} == {("valide", "Matteo", "11546")}
    assert {(x["FOR"], x["statut"], x["relu_par"]) for x in refs.alias.values()} == {
        ("FOR.10455", "valide", "Matteo"), ("FOR.11886", "valide", "Matteo")}
    assert {(m, x["statut"]) for (_, m), x in refs.decides.items()} == {
        ("met:MET.554", "rejete"), ("met:MET.436", "rejete"), ("met:MET.28", "rejete"), ("met:MET.762", "rejete")}


@SANS_BASE
def test_seul_ce_qui_est_relu_est_lisible():
    con = lecture(BASE)
    lus = {(r[0], r[1]) for r in con.execute("SELECT de, metier FROM metier_lu")}
    valides = {(r[0], r[1]) for r in con.execute("SELECT de, vers FROM lien WHERE nature = 'accessible_avec' AND "
                                                  "statut = 'valide'")}
    assert lus == valides and len(lus) == 82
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
    r = _appel(outils_relus, mention="licence Mathématiques")
    assert mt.LIBELLE_APRES_MASTER.format(mention="Actuariat") in r.texte
    assert "Concours externe du CAPES, section mathématiques" in r.texte
    assert "accessible à bac+3" in r.texte


def test_prof_de_maths_par_les_etapes(outils_relus):
    r = _appel(outils_relus, metier="professeur de maths ou de physique-chimie")
    assert r.meta["metiers_ids"] == ["met:MET.85"]
    for attendu in ("Concours externe du CAPES", "Master M2E", "sessions 2026 et 2027", "jusqu'en 2027"):
        assert attendu in r.texte, attendu


def test_actuaire_vers_master_et_licences_compatibles(outils_relus):
    r = _appel(outils_relus, metier="actuaire")
    assert "master Actuariat" in r.texte and "licences compatibles" in r.texte


def test_mention_avec_for_sans_metier_le_dit(outils_relus):
    # Brut du 15/09/2026 : MPCI et Sciences biomédicales ont une FOR et aucun métier (Gestion en avait aucun au cache
    # du 14/06, et en a 6 au 15/09 : la prémisse de la phase A ne tenait plus, vu au premier passage de ce test).
    con = outils_relus.base.con
    assert con.execute("SELECT valeur FROM identifiant WHERE noeud_id = 'dn:licence:MATHEMATIQUES PHYSIQUE CHIMIE "
                       "INFORMATIQUE' AND systeme = 'onisep_for'").fetchone()[0] == "FOR.10314"
    r = _appel(outils_relus, mention="licence Mathématiques, physique, chimie, informatique")
    assert mt.SANS_METIER_DIRECT in r.texte and mt.LIBELLE_APRES_MASTER.split(" {")[0] in r.texte


def test_fiche_hors_fil_refus_explicite(outils_relus):
    hors = next(f["id"] for f in outils_relus.index if f["type"] == "bts")
    r = _appel(outils_relus, id=hors)
    assert mt.PAS_RELIE in r.texte and r.meta["nb"] == 0


def test_metier_hors_fil_refus_explicite(outils_relus):
    r = _appel(outils_relus, metier="infirmier")
    assert "pas encore relié ce métier" in r.texte and r.meta["nb"] == 0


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
    # Empreintes mesurées sur origin/main (785a1bf8) le 05/10/2026, avant le code de la v2h.
    assert empreinte(catalogue(False, True, True)) == "301c1153384e"
    assert empreinte(catalogue(False, False, True)) == "9730b8e21ba0"
    assert empreinte(catalogue(True, True, True)) == "e8aff404c622"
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
    assert sv2.attendu() is sv2.ATTENDU_V2H and sv2.ATTENDU_V2H["src_v2_sha"] == sv2.sha_src_v2()
    monkeypatch.setattr(sv2, "VERSION", "v2g")
    _, pipeline = sv2.fabrique_mistral(OutilsMetiers())()
    assert not pipeline.metiers and not any(t["function"]["name"] == "metiers" for t in pipeline.catalogue)
    assert sv2.attendu() is sv2.ATTENDU
