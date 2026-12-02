"""Lot correctif Métiers v0.5 (contrat docs/metiers/CONTRAT-metiers.md, section 14 ; ordre 2026-10-06-0841).

Chaque mécanisme a son témoin positif (il rougit sur le défaut relevé par l'audit du 06/10), son témoin négatif (il
reste vert sur une réponse juste) et son levier (`ORIENTIA_SABOTAGE_V2`, qui rend le comportement d'avant). Les cas
viennent des scripts de reproduction de l'audit (`~/projets/_orientai-ref/metiers/audit-2026-10-06/scripts/repro/`),
rejoués ici sur le vrai code : l'état de conversation passe par `noter_resultat`, le chemin de la boucle du cerveau.

La base est celle de la prod (`c44cb994d85e`, inchangée par ce lot) : `METIERS_BASE=<chemin>`, par défaut
data/processed/base_etape_c.sqlite ; sans elle, les tests sautent avec leur raison (non joués, jamais verts).
"""
from __future__ import annotations

import json
import os
import re
import sqlite3
from pathlib import Path

import pytest

from src.v2 import metiers as mt
from src.v2 import verificateur as vf

RACINE = Path(__file__).resolve().parents[1]
BASE = Path(os.environ.get("METIERS_BASE", RACINE / "data/processed/base_etape_c.sqlite"))
TEMOINS = json.loads((RACINE / "tests/fixtures/metiers_v05/temoins_prod_2026-10-05.json").read_text(encoding="utf-8"))


def _base_metiers() -> bool:
    if not BASE.exists():
        return False
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        return bool(con.execute("SELECT 1 FROM sqlite_master WHERE name = 'metier_lu'").fetchone())


pytestmark = pytest.mark.skipif(not _base_metiers(), reason="base métiers non construite (METIERS_BASE)")


@pytest.fixture(scope="module")
def outils():
    from src.v2.outils import Outils
    o = Outils(chemin_base=str(BASE), conversation=True, fil=True)
    o.activer_metiers()
    return o


@pytest.fixture(scope="module")
def pipeline(outils):
    from src.v2.pipeline import Pipeline

    class Filtre:
        def classify(self, *a, **k):
            raise AssertionError("non appelé")

    return Pipeline(client=None, outils=outils, classifieur=Filtre(), connaissance=False, conversation=True, fil=True,
                    metiers=True)


def jouer(outils, appels, profil=None):
    """Exécute les outils et met l'état à jour par le chemin de la boucle (`noter_resultat`)."""
    from src.v2.pipeline import EtatConversation, noter_resultat
    etat = EtatConversation()
    if profil:
        etat.profil = etat.profil.model_copy(update=profil)
    trace = {"outils": [], "verifications": [], "phrases_retirees": []}
    for nom, args in appels:
        res = outils.executer(nom, json.dumps(args), etat)
        noter_resultat(nom, res, etat, fil=True, metiers=True)
        trace["outils"].append({"nom": nom, "execute": True, "erreur": res.erreur, "meta": res.meta, "texte": res.texte})
    return etat, trace


def _appel(outils, **kw):
    from src.v2.pipeline import EtatConversation
    r = outils.executer("metiers", kw, EtatConversation())
    assert not r.erreur, r.texte
    return r


def _bloc(texte: str, entete: str) -> list[str]:
    """Lignes de liste qui suivent une ligne d'en-tête, jusqu'à la première ligne hors liste."""
    lignes = texte.split("\n")
    i = lignes.index(entete)
    out = []
    for ligne in lignes[i + 1:]:
        if not ligne.startswith("- "):
            break
        out.append(ligne)
    return out


def _lecture():
    return sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)


# ── G1 : sortie par source, couples rendus dans l'état ──────────────────────────────────────────────────────────
def test_g1_licences_compatibles_se_relisent_une_a_une(outils):
    r = _appel(outils, metier="data scientist")
    compat = _bloc(r.texte, mt.BLOC_COMPAT)
    assert len(compat) == 7      # + Économétrie, statistiques et Management des SI (relus en 13393), mesuré le 22/10 sur 83e045a43393 et 3bf1c42f6f27
    con, virgules = _lecture(), 0
    for ligne in compat:
        m = re.match(r"- master « (.+?) » : (.*)$", ligne)
        attendues = [x for (x,) in con.execute(
            "SELECT l.libelle_de FROM lien_lu l JOIN noeud n ON n.noeud_id = l.vers WHERE n.libelle = ? AND "
            "l.nature = 'compatible_reglementaire' AND l.vers LIKE 'dn:master:%' ORDER BY l.libelle_de", (m.group(1),))]
        lues = re.findall(r"« (.+?) »", m.group(2))
        assert lues == attendues and len(lues) == len(m.group(2).split(" ; "))
        virgules += sum("," in x for x in lues)
    assert virgules >= 6                       # les libellés à virgule restent entiers (audit C, M7)
    # La précision de sens ne couvre que le bloc Onisep : une seule fois, avant le bloc du MESR.
    assert r.texte.count(mt.PRECISION_SENS) == 1
    assert r.texte.index(mt.PRECISION_SENS) < r.texte.index(mt.BLOC_COMPAT)


def test_g1_l_etat_garde_les_diplomes_rendus_par_metier_et_leur_source(outils):
    etat, _ = jouer(outils, [("metiers", {"metier": "data scientist"})])
    couples = etat.metiers_couples["met:MET.512"]
    onisep = {c["libelle"] for c in couples if c["source"] == mt.SOURCE_FICHES}
    assert onisep == {"Mathématiques", "Mathématiques appliquées, statistique", "Mathématiques et applications",
                      "Mathématiques et informatique appliquées aux sciences humaines et sociales - MIASHS",
                      "Science des données",
                      # Lot 1 éco-gestion : mentions éco relues en 13393, mesuré le 22/10 sur 83e045a43393 et 3bf1c42f6f27.
                      "Management des systèmes d'information", "Économétrie, statistiques"}
    assert all(c["niveau"] == "master" and c["minimale"] for c in couples if c["source"] == mt.SOURCE_FICHES)
    info = [c for c in couples if c["mention"] == "INFORMATIQUE"]
    assert info and all(c["niveau"] == "licence" and c["source"] == "annexe_compat_licence_master_2026" and c["via"]
                        for c in info)
    assert etat.metiers_niveaux["met:MET.512"] == "bac + 5"


def test_g1_levier_sortie_melangee(outils, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "sortie_melangee")
    r = _appel(outils, metier="data scientist")
    assert mt.BLOC_COMPAT not in r.texte and "licences compatibles (liste officielle 2026) : Economie, mathématiques" in r.texte


# ── G2 : C4 adosse les masters rendus par metiers ───────────────────────────────────────────────────────────────
FIDELE_8B = "Après un master Actuariat, l'Onisep cite le métier d'actuaire, accessible avec ce diplôme."
FIDELE_8 = "Selon l'Onisep, data scientist est accessible avec un master Science des données, formation minimale."


def test_g2_reponse_fidele_aux_masters_de_metiers_reste_intacte(outils, pipeline):
    etat, trace = jouer(outils, [("metiers", {"mention": "licence Mathématiques"})])        # repro_5.py, cas 8b
    v = pipeline._controler(FIDELE_8B, etat, [], trace)
    assert v["suites_non_adossees"] == []
    assert pipeline._nettoyer(FIDELE_8B, v, etat, [], trace, absences=True).startswith(FIDELE_8B)
    etat, trace = jouer(outils, [("metiers", {"metier": "data scientist"})])                # repro_c5.py, cas 8
    assert pipeline._controler(FIDELE_8, etat, [], trace)["suites_non_adossees"] == []


def test_g2_un_master_rendu_par_aucun_outil_reste_releve(outils, pipeline):
    etat, trace = jouer(outils, [("metiers", {"metier": "data scientist"})])
    v = pipeline._controler("Tu peux aussi viser un master Cybersécurité.", etat, [], trace)
    assert [x["mention"] for x in v["suites_non_adossees"]] == ["Cybersécurité"]


def test_g2_levier_c4_ignore_metiers(outils, pipeline, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "c4_ignore_metiers")
    etat, trace = jouer(outils, [("metiers", {"mention": "licence Mathématiques"})])
    v = pipeline._controler(FIDELE_8B, etat, [], trace)
    assert [x["mention"] for x in v["suites_non_adossees"]] == ["Actuariat"]
    assert pipeline._nettoyer(FIDELE_8B, v, etat, [], trace, absences=True) == vf.REPONSE_VIDE


# ── M1 : la physique-chimie ne reçoit pas la voie du CAPES de maths (décision de Matteo 11579) ──────────────────
def test_m1_physique_chimie_sans_la_voie_des_maths(outils):
    r = _appel(outils, metier="enseignante en physique-chimie")
    assert r.meta["metiers_ids"] == ["met:MET.85"]
    assert "section mathématiques" not in r.texte and "pas encore reliée" in r.texte
    assert "la voie des mathématiques" in r.texte and "celle de la physique-chimie" in r.texte


def test_m1_prof_de_maths_garde_sa_voie_et_dit_qu_elle_seule_est_reliee(outils):
    r = _appel(outils, metier="prof de maths")
    assert "Concours externe du CAPES, section mathématiques" in r.texte
    assert "Voie reliée : celle des mathématiques seulement" in r.texte
    r = _appel(outils, mention="licence Mathématiques")
    assert "professeur/e de maths ou de physique-chimie (voie reliée : celle des mathématiques seulement)" in r.texte


def test_m1_levier_voie_toutes_disciplines(outils, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "voie_toutes_disciplines")
    assert "section mathématiques" in _appel(outils, metier="enseignante en physique-chimie").texte


# ── M2 : mise en garde du contrat 5.2 ───────────────────────────────────────────────────────────────────────────
def test_m2_mise_en_garde_apres_l_etape_capes(outils):
    for mention in ("licence Gestion", "licence Sciences biomédicales"):
        lignes = _appel(outils, mention=mention).texte.split("\n")
        i = next(k for k, x in enumerate(lignes) if x.startswith("Étape possible") and "CAPES" in x)
        assert lignes[i + 1] == (f"{mt.MISE_EN_GARDE_CONCOURS} "
                                 f"{mt.MISE_EN_GARDE_AUTRE.format(mention=mention.split(' ', 1)[1])}")
    lignes = _appel(outils, mention="licence Mathématiques").texte.split("\n")
    i = next(k for k, x in enumerate(lignes) if x.startswith("Étape possible") and "CAPES" in x)
    assert lignes[i + 1] == mt.MISE_EN_GARDE_CONCOURS                   # une licence de maths : la première moitié


def test_m2_levier_sans_mise_en_garde(outils, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "sans_mise_en_garde")
    assert mt.MISE_EN_GARDE_CONCOURS not in _appel(outils, mention="licence Gestion").texte


# ── M3 : la liste des diplômes d'un métier dit sa limite (partie outil) ─────────────────────────────────────────
def test_m3_liste_limitee_dite(outils, monkeypatch):
    r = _appel(outils, metier="data scientist")
    assert mt.LISTE_LIMITEE in r.texte and r.meta["liste_limitee"]
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "liste_complete")
    assert mt.LISTE_LIMITEE not in _appel(outils, metier="data scientist").texte


# ── M4 : chaque source dit ce qu'elle dit (partie outil) ────────────────────────────────────────────────────────
def test_m4_voie_onisep_rendue_et_phrase_generale_retiree(outils):
    r = _appel(outils, metier="prof de maths")
    assert "ne viennent pas de lui" not in r.texte and mt.BLOC_VOIE in r.texte
    assert "dès la L3" in r.meta["textes_source"]["met:MET.85"][mt.SOURCE_FICHES]
    assert "M2E" in r.meta["textes_source"]["met:MET.85"][mt.SOURCE_FICHES]
    r = _appel(outils, metier="enseignant-chercheur")
    # L'extrait relu L5 fait partie de la voie de la fiche : rendu une seule fois.
    assert r.texte.count("Pour accéder aux postes de maîtres de conférences") == 1
    assert "doctorat" in r.meta["textes_source"]["met:MET.880"][mt.SOURCE_FICHES]


def test_m4_levier_source_generale(outils, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "source_generale")
    r = _appel(outils, metier="prof de maths")
    assert mt.SOURCE_ETAPES_V04 in r.texte and mt.BLOC_VOIE not in r.texte


# ── M7 (a) : public de la disposition transitoire ───────────────────────────────────────────────────────────────
def test_m7_public_de_la_transition_et_niveau_de_l_eleve(outils):
    etat, trace = jouer(outils, [("metiers", {"metier": "prof de maths"})], profil={"niveau_actuel": "terminale"})
    texte = trace["outils"][0]["texte"]
    assert mt.TRANSITION_PUBLIC in texte and mt.TRANSITION_PAS_CONCERNE.format(niveau="terminale") in texte
    _, trace = jouer(outils, [("metiers", {"metier": "prof de maths"})], profil={"niveau_actuel": "bac+4"})
    assert mt.TRANSITION_CONCERNE.format(niveau="bac+4") in trace["outils"][0]["texte"]
    _, trace = jouer(outils, [("metiers", {"metier": "prof de maths"})])
    assert mt.TRANSITION_PUBLIC in trace["outils"][0]["texte"] and "D'après ton niveau" not in trace["outils"][0]["texte"]


def test_m7_levier_temps_eleve_ignore_cote_outil(outils, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "temps_eleve_ignore")
    assert mt.TRANSITION_PUBLIC not in _appel(outils, metier="prof de maths").texte


# ── Mineurs (contrat 17) ────────────────────────────────────────────────────────────────────────────────────────
def test_mineur_sigle_et_apostrophe_acceptes(outils):
    assert _appel(outils, mention="licence MIASHS").texte.startswith(
        "Métiers de licence Mathématiques et informatique appliquées aux sciences humaines et sociales.")
    assert "actuaire" in _appel(outils, mention="master d'Actuariat").meta["metiers"]
    from src.v2.pipeline import EtatConversation
    r = outils.executer("metiers", {"mention": "licence de maths"}, EtatConversation())
    assert r.erreur == "filtre_invalide"                   # « maths » n'est ni un sigle ni une mention : refus, avec propositions


def test_mineur_source_onisep_seulement_si_un_lien_onisep_est_rendu(outils):
    assert "Source : Onisep" in _appel(outils, mention="licence Mathématiques").texte
    r = _appel(outils, mention="licence Sciences biomédicales")
    if "Source : Ministère de l'Éducation nationale" not in r.texte or "Source : Onisep" in r.texte:
        # Train P1 (B219) : sur la base L3, « Sciences biomédicales » est reliée à l'Onisep (relectures 13645), et aucune
        # des 659 mentions de la base ne cite le ministère sans l'Onisep (docs/couverture/p1/temoins_b219.py, mesure du
        # 27/10 : docs/couverture/p1/mesures/temoins_b219_base_l3.json). Cette moitié n'a pas de témoin sur cette base ;
        # elle reste jouée sur la base v2p (METIERS_BASE).
        pytest.skip("aucune mention ne cite le ministère sans l'Onisep sur cette base (mesure du 27/10, base L3)")
    assert "Source : Onisep" not in r.texte


# ── C5 v0.5 : relevés lus contre l'état de la conversation ──────────────────────────────────────────────────────
def c5(pipeline, outils, appels, texte, profil=None):
    etat, _ = jouer(outils, appels, profil)
    return pipeline._c5(texte, etat)


def _rouges(v: dict) -> set[str]:
    return {k for k, x in v.items() if x}


DS_PROD = TEMOINS["temoins"]["data-scientist-miashs"]
APPELS_DS = [("metiers", {"metier": "data scientist"}),
             ("suites", {"mention": "Mathématiques et informatique appliquées aux sciences humaines et sociales"})]


# G3 : couple (diplôme, métier), niveau, attribution du couple
def test_g3_cas1_reponse_de_prod_data_scientist_rougit(pipeline, outils):
    # La voie d'accès de la fiche Onisep rendue cite « informatique » parmi les masters : le couple est rendu ; ce qui
    # est faux, c'est « formation minimale » pour un master qui n'est pas un couple Onisep direct.
    v = c5(pipeline, outils, APPELS_DS, DS_PROD["reponse"])
    assert any(x["terme"] == "informatique" and "formation minimale" in x["phrase"] for x in v["attribution_fautive"])
    # Sans la voie d'accès rendue (outil d'avant, levier source_generale), le couple lui-même n'est pas rendu.
    from src.v2 import pipeline as pl  # noqa: F401
    etat, _ = jouer(outils, APPELS_DS)
    for t in etat.metiers_textes.values():
        t.pop(mt.SOURCE_FICHES, None)
    v = pipeline._c5(DS_PROD["reponse"], etat)
    assert any(x["diplome"] == "master informatique" for x in v["couples_non_rendus"])


def test_g3_cas2_diplome_jamais_rendu(pipeline, outils):
    v = c5(pipeline, outils, [("metiers", {"metier": "data scientist"})],
           "Selon l'Onisep, le métier de data scientist est accessible avec une licence Informatique ou un BUT Science "
           "des données, qui en sont la formation minimale.")
    assert {x["diplome"] for x in v["couples_non_rendus"]} >= {"but science des donnees"}
    assert v["attribution_fautive"]


def test_g3_cas3_metier_rattache_a_une_autre_licence(pipeline, outils):
    v = c5(pipeline, outils, [("metiers", {"mention": "licence Mathématiques"})],
           "Selon l'Onisep, la licence Physique est la formation minimale pour devenir statisticien.")
    assert [x["diplome"] for x in v["couples_non_rendus"]] == ["licence physique"]


def test_g3_cas4_niveau_faux(pipeline, outils):
    v = c5(pipeline, outils, [("metiers", {"mention": "licence Mathématiques"})],
           "Selon l'Onisep, avec la licence Mathématiques, data scientist dès bac+3.")
    assert [x["metier"] for x in v["niveaux_faux"]] == ["data scientist (experte en mégadonnées)"]


FIDELE_DS = ("Selon l'Onisep, data scientist est accessible avec un master Mathématiques, Mathématiques appliquées, "
             "statistique, Mathématiques et applications, MIASHS ou Science des données : c'est la formation minimale "
             "pour exercer ce métier, de niveau bac+5.")


def test_g3_temoins_negatifs_reponses_justes(pipeline, outils):
    v = c5(pipeline, outils, [("metiers", {"metier": "data scientist"})], FIDELE_DS)
    assert not (v["couples_non_rendus"] or v["niveaux_faux"] or v["attribution_fautive"]), v
    l1 = TEMOINS["temoins"]["L1-maths-metiers"]
    v = c5(pipeline, outils, [("metiers", {"mention": "licence Mathématiques"}), ("suites", {"mention": "Mathématiques"})],
           l1["reponse"])
    assert not (v["couples_non_rendus"] or v["niveaux_faux"]), (v["couples_non_rendus"], v["niveaux_faux"])
    prof = TEMOINS["temoins"]["prof-de-maths"]
    v = c5(pipeline, outils, [("metiers", {"metier": "professeur de mathématiques"})], prof["reponse"])
    assert not (v["couples_non_rendus"] or v["niveaux_faux"]), (v["couples_non_rendus"], v["niveaux_faux"])


def test_g3_levier_couple_laisse_passer(pipeline, outils, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "couple_laisse_passer")
    v = c5(pipeline, outils, APPELS_DS, DS_PROD["reponse"])
    assert not (v["couples_non_rendus"] or v["niveaux_faux"])


# G4 : attribution dans la portée, affirmative
def test_g4_ministere_seulement_dans_une_phrase_sur_la_compatibilite(pipeline, outils):
    texte = ("Pour devenir professeur de maths : licence, puis CAPES, puis master M2E. Par ailleurs, la licence "
             "Mathématiques est jugée compatible par le ministère avec 25 mentions de master.")     # repro_3.py, cas 5'
    v = c5(pipeline, outils, [("metiers", {"metier": "prof de maths"}), ("suites", {"mention": "Mathématiques"})], texte)
    assert [x["noeud"] for x in v["sans_attribution"]] == ["met:MET.85"]
    juste = ("Pour devenir professeur de maths : licence, puis CAPES, puis master M2E (devenirenseignant.gouv.fr).")
    v = c5(pipeline, outils, [("metiers", {"metier": "prof de maths"})], juste)
    assert not v["sans_attribution"]


def test_g4_onisep_dans_une_negation_ne_compte_pas(pipeline, outils):
    v = c5(pipeline, outils, [("metiers", {"metier": "data scientist"})],
           "Tu peux devenir data scientist avec un master Science des données. Je ne cite pas l'Onisep ici.")
    assert v["sans_attribution"]                                                        # repro_c5.py, cas 7


def test_g4_doctorat_attribue_a_l_onisep_selon_ce_qui_a_ete_rendu(pipeline, outils):
    phrase = "L'Onisep cite le doctorat comme étape possible après ce master, vers le métier d'enseignant-chercheur."
    v = c5(pipeline, outils, [("metiers", {"mention": "master Mathématiques appliquées, statistique"})], phrase)
    assert [x["terme"] for x in v["attribution_fautive"]] == ["DOCTORAT"]          # rejeu p1 Q3 : l'arrêté, pas l'Onisep
    juste = "Selon la fiche Onisep, il faut un doctorat pour devenir enseignant-chercheur."
    v = c5(pipeline, outils, [("metiers", {"metier": "enseignant-chercheur"})], juste)
    assert not v["attribution_fautive"]                       # M4 : la voie de la fiche Onisep rendue porte le doctorat


def test_g4_levier_attribution_partout(pipeline, outils, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "attribution_partout")
    v = c5(pipeline, outils, [("metiers", {"metier": "data scientist"})],
           "Tu peux devenir data scientist avec un master Science des données. Je ne cite pas l'Onisep ici.")
    assert not v["sans_attribution"]


# M1, M3 (côté C5)
def test_m1_c5_voie_des_maths_donnee_a_la_physique_chimie(pipeline, outils):
    v = c5(pipeline, outils, [("metiers", {"metier": "enseignante en physique-chimie"})],
           "Pour devenir enseignante en physique-chimie : CAPES section mathématiques puis M2E.")
    assert v["voie_hors_discipline"]
    v = c5(pipeline, outils, [("metiers", {"metier": "enseignante en physique-chimie"})],
           "Pour devenir enseignante en physique-chimie, il faut le CAPES de sa section, que je n'ai pas encore relié.")
    assert not v["voie_hors_discipline"]


def test_m3_c5_liste_presentee_comme_complete(pipeline, outils, monkeypatch):
    appels = [("metiers", {"metier": "data scientist"})]
    assert c5(pipeline, outils, appels, "Seuls ces 5 masters permettent de devenir data scientist.")["exhaustivite"]
    assert not c5(pipeline, outils, appels, FIDELE_DS)["exhaustivite"]
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "liste_complete")
    assert not c5(pipeline, outils, appels, "Seuls ces 5 masters permettent de devenir data scientist.")["exhaustivite"]


# M5 : pluriels et formes courantes
def test_m5_pluriels_vus(pipeline, outils):
    v = c5(pipeline, outils, [], "Ce master forme des actuaires, des cryptologues et des statisticiens.")
    assert {x["metier"] for x in v["metiers_non_adosses"]} == {"actuaire", "cryptologue", "statisticien/ne"}


def test_m5_formes_courantes_exclues_de_c5_seulement(pipeline, outils):
    for texte in ("Je peux t'aider à structurer ton projet d'orientation.",
                  "Le BTS CG prépare à la gestion comptable.", "Un calculateur en ligne te donnera ta moyenne."):
        assert not c5(pipeline, outils, [], texte)["metiers_non_adosses"], texte
    assert c5(pipeline, outils, [], "Tu pourrais devenir actuaire.")["metiers_non_adosses"]
    assert _appel(outils, metier="comptable").meta["metiers_ids"] == ["met:MET.11"]     # l'outil le résout toujours


def test_m5_levier_pluriels_et_formes(monkeypatch):
    with _lecture() as con:
        avec = mt.lexique(con)
        monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "pluriels_et_formes")
        sans = mt.lexique(con)
    assert "STRUCTURER" in sans and "STRUCTURER" not in avec
    assert not vf.metiers_nommes("Ce master forme des actuaires.", sans)


# M6 : R2 entière
def test_m6_debouches_et_mene_a(pipeline, outils):
    l1 = TEMOINS["temoins"]["L1-maths-metiers"]
    v = c5(pipeline, outils, [("metiers", {"mention": "licence Mathématiques"}), ("suites", {"mention": "Mathématiques"})],
           l1["reponse"])
    assert any("débouchés solides" in x["phrase"] for x in v["formulations_interdites"])
    v = c5(pipeline, outils, [("metiers", {"metier": "enseignant-chercheur"})],
           "Un doctorat en mathématiques mène au métier d'enseignant-chercheur.")
    assert v["formulations_interdites"]
    v = c5(pipeline, outils, [("metiers", {"mention": "master Actuariat"})],
           "Selon l'Onisep, actuaire est accessible avec ce diplôme. Ce diplôme est jugé suffisant.")
    assert v["formulations_interdites"]


def test_m6_temoins_negatifs(pipeline, outils, monkeypatch):
    assert not c5(pipeline, outils, [], "Cette licence mène au master Actuariat.")["formulations_interdites"]
    assert not c5(pipeline, outils, [], "Les débouchés de cette licence sont variés.")["formulations_interdites"]
    v = c5(pipeline, outils, [("metiers", {"mention": "master Actuariat"})],
           "La licence Mathématiques mène au master Actuariat. Selon l'Onisep, actuaire est accessible avec ce "
           "diplôme, formation minimale.")
    assert not v["formulations_interdites"]
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "r2_partielle")
    l1 = TEMOINS["temoins"]["L1-maths-metiers"]
    v = c5(pipeline, outils, [("metiers", {"mention": "licence Mathématiques"})], l1["reponse"])
    assert not any("débouchés solides" in x["phrase"] for x in v["formulations_interdites"])


# M7 (b, c, d) : le temps de l'élève
CIBLE = RACINE / "results/demo/2026-10-05-metiers-cible"


def _tour(dossier: Path, passe: int, qid: str) -> str:
    r = json.loads((dossier / f"reponses_v2h_passe{passe}.json").read_text(encoding="utf-8"))
    ev = next(c for c in r["conversations"] if c["id"] == qid)["tours"][0]["evenements"]
    return next(x["content"] for x in ev if x["type"] == "token")


def test_m7_temoins_positifs(pipeline, outils):
    appels = [("metiers", {"metier": "prof de maths"})]
    portes = ("Tu pourras présenter le CAPES dès la fin de ta licence, ou passer d'abord par le master : les deux portes "
              "existeront encore ces prochaines années.")
    assert c5(pipeline, outils, appels, portes)["temps_eleve"]
    assert c5(pipeline, outils, appels, _tour(CIBLE, 3, "Q4"))["temps_eleve"]          # « 2. Le master M2E [...] 3. Le CAPES »
    monmaster = ("Le master M2E dure deux ans. Pour les formations concrètes, regarde sur MonMaster et les sites des "
                 "Inspé.")
    assert c5(pipeline, outils, appels, monmaster)["temps_eleve"]


def test_m7_temoins_negatifs(pipeline, outils, monkeypatch):
    appels = [("metiers", {"metier": "prof de maths"})]
    prof = TEMOINS["temoins"]["prof-de-maths"]["reponse"]
    assert not c5(pipeline, outils, appels, prof)["temps_eleve"]
    for juste in ("Le concours à bac+5 continue de façon transitoire pour les sessions 2026 et 2027, pour les étudiants "
                  "déjà en master.",
                  "Le M2E ne se candidate pas sur MonMaster : l'affectation se fait sur SIAL.",
                  "Tu passes le CAPES en fin de L3, puis tu fais le master M2E."):
        assert not c5(pipeline, outils, appels, juste)["temps_eleve"], juste
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "temps_eleve_ignore")
    assert not c5(pipeline, outils, appels, _tour(CIBLE, 3, "Q4"))["temps_eleve"]


# Garantie et pipeline : un relevé neuf réécrit, puis retire
def test_garantie_couvre_les_releves_neufs(outils):
    from tests.test_metiers import _pipeline_v2h
    from src.v2.pipeline import EtatConversation
    faux = DS_PROD["reponse"]
    p, m = _pipeline_v2h(outils, [("", [("metiers", {"metier": "data scientist"})]), faux, faux])
    r = p.repondre("Data scientist, c'est possible après une licence MIASHS ?", EtatConversation())
    consigne = m.recus[2]["messages"][-1]["content"]
    assert "Informatique" in consigne and "« formation minimale » ne vaut que" in consigne
    assert "Informatique." not in r["reponse"] and r["trace"]["garantie_metiers"]
    assert r["reponse"] != vf.REPONSE_VIDE


def test_mineur_c4_voit_un_master_apres_le_mot_parcours(outils):
    from src.v2.outils import Outils  # noqa: F401  (lexique des masters de la v2g, chargé par la fixture)
    assert not any("PARCOURS" in k for k in outils.lexique_masters)
    assert [x["mention"] for x in vf.suites_nommees("Le parcours conseillé : master Actuariat.",
                                                    outils.lexique_masters)] == ["Actuariat"]


def test_mineur_etape_d_un_nom_a_preciser(outils):
    from src.v2 import phrases as ph
    from src.v2.pipeline import EtatConversation
    r = outils.executer("metiers", {"metier": "chercheur"}, EtatConversation())
    # B810 : le cas « à préciser » dit à l'élève que Claire choisit (Matteo 16278), plus « nom de métier à préciser ».
    assert ph.etape("metiers", {"metier": "chercheur"}, r, ph.Affichage()).fin == "Plusieurs métiers proches, je choisis le bon"
    # « astronaute » rapproche depuis le lot 1 éco-gestion un métier relu (« responsable des produits structurés
    # actions », B136), mesuré le 22/10 sur 83e045a43393 et 3bf1c42f6f27 : le cas « aucun » se mesure sur un nom que rien ne rapproche.
    r = outils.executer("metiers", {"metier": "licorne"}, EtatConversation())
    assert ph.etape("metiers", {"metier": "licorne"}, r, ph.Affichage()).fin \
        == "Rien de sûr sur ce métier dans mes sources, je te le dirai"


# ── Après la passe 1 du banc v0.5 (06/10) : défauts lus dans les réponses réelles, corrigés par mécanisme ───────────
PASSE1 = json.loads((RACINE / "results/demo/2026-10-06-metiers-v05/reponses_passe1.json").read_text(encoding="utf-8"))
OUTILS_REJOUES = ("metiers", "suites", "chercher_masters", "lire_fiche", "trouver_formation", "mettre_a_jour_profil")


def _tour_passe1(outils, qid, message):
    """Tour de la passe 1 et état de conversation reconstruit par rejeu de ses appels archivés."""
    conv = next(c for c in PASSE1["conversations"] if c["id"] == qid)
    appels = [(o["nom"], o.get("arguments") or {}) for t in conv["tours"][:message] for o in t["outils"]
              if o["nom"] in OUTILS_REJOUES and not o.get("erreur")]
    etat, _ = jouer(outils, appels)
    return conv["tours"][message - 1], etat


def test_passe1_q11_tete_de_puce_vue_par_c5(outils, pipeline, monkeypatch):
    t, etat = _tour_passe1(outils, "Q1", 1)
    v = pipeline._c5(t["reponse"], etat)
    # Depuis la relecture 11784 (lots 1-2), « ingénieur/e machine learning » est un métier relu du master Informatique :
    # l'outil le rend pour ce master, C5 ne le relève plus ; les trois autres ne sont toujours pas ses métiers.
    assert {x["metier"] for x in v["couples_non_rendus"] if x["diplome"] == "master informatique"} == {
        "data analyst (analyste de données)", "data manager (gestionnaire des données)",
        "data scientist (experte en mégadonnées)"}
    # Témoin négatif : la ligne fidèle de la même réponse n'est pas relevée.
    assert not any("Actuariat" in x["phrase"] for x in v["couples_non_rendus"])
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "couple_laisse_passer")
    assert not pipeline._c5(t["reponse"], etat)["couples_non_rendus"]


def test_passe1_niveau_d_un_diplome_n_est_pas_celui_du_metier(outils, pipeline):
    t, etat = _tour_passe1(outils, "Q1", 1)
    juste = t["phrases_retirees"][0]                 # « [...] le concours [...], qui demande une licence (bac +3) [...] »
    assert "licence (bac +3)" in juste and not pipeline._c5(juste, etat)["niveaux_faux"]
    v = c5(pipeline, outils, [("metiers", {"mention": "licence Mathématiques"})],
           "Selon l'Onisep, avec la licence Mathématiques, data scientist dès bac+3.")
    assert v["niveaux_faux"]                          # cas 4b : toujours rouge


def test_passe1_intro_de_liste_au_dessus_d_une_ligne_vide_et_de_sous_titres(outils, pipeline):
    for qid, avant in (("Q3", 17), ("Q7", 2)):
        t, etat = _tour_passe1(outils, qid, 1)
        assert len(pipeline._c5(t["brouillons"][0], etat)["sans_attribution"]) < avant / 4, qid
    sans = "Voici les métiers du master.\n\n**Données**\n- actuaire\n- statisticien"
    etat, _ = jouer(outils, [("metiers", {"mention": "master Actuariat"})])
    assert pipeline._c5(sans, etat)["sans_attribution"]            # aucune source nulle part : relevé


def test_passe1_residus_apres_retrait(outils, pipeline, monkeypatch):
    t, _ = _tour_passe1(outils, "Q10", 2)
    b = t["brouillons"][-1]
    assert vf.phrases_dependantes(b, set(t["phrases_retirees"])) == {
        "C'est le versant appliqué des maths, et ce n'est pas un relevé de ce que font les diplômés."}
    orphelin = "Intro.\n\n**L'enseignement**\nSource : Ministère de l'Éducation nationale.\n\n**En résumé**\nTexte."
    assert vf.titres_orphelins(orphelin) == "Intro.\n\n**En résumé**\nTexte."
    assert vf.titres_orphelins("**Titre**\nUne phrase.") == "**Titre**\nUne phrase."
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "residus_gardes")
    assert not vf.phrases_dependantes(b, set(t["phrases_retirees"])) and vf.titres_orphelins(orphelin) == orphelin


def test_passe1_mene_a_ce_metier(outils, pipeline):
    t, etat = _tour_passe1(outils, "Q6", 1)
    assert any("mènent à ce métier" in x["phrase"] for x in pipeline._c5(t["brouillons"][0], etat)["formulations_interdites"])
    assert not pipeline._c5("Cette licence mène au master Actuariat.", etat)["formulations_interdites"]


def test_passe1_fausse_absence_de_remuneration(outils, pipeline):
    t, etat = _tour_passe1(outils, "Q4", 1)
    assert [x["phrase"] for x in pipeline._c5(t["reponse"], etat)["fausses_absences"]] == [
        "Je n'ai pas de montant officiel de cette rémunération dans ma base."]
    juste = "Je n'ai pas de chiffre officiel de salaire pour ce métier."
    assert not pipeline._c5(juste, etat)["fausses_absences"]


def test_omissions_completees_par_le_code_sans_reecriture(outils):
    """Décision de Jarvis du 06/10 : source ou sens absents ne déclenchent plus de réécriture ; le code les ajoute.
    Témoin : le brouillon réel de Q6.1 (seul relevé : sans_sens) ; le texte complété est vert au décideur."""
    import importlib.util

    from src.v2.pipeline import EtatConversation
    from tests.test_metiers import _pipeline_v2h
    t, _ = _tour_passe1(outils, "Q6", 1)
    # Le brouillon réel moins sa dernière offre (« les formations qui mènent à ce métier » : R2, réécrite à bon droit).
    brouillon = "\n".join(l for l in t["brouillons"][0].split("\n") if "mènent à ce métier" not in l)
    assert brouillon != t["brouillons"][0]
    p, m = _pipeline_v2h(outils, [("", [("metiers", {"metier": "statisticien"})]), brouillon])
    r = p.repondre("Combien gagne un statisticien ?", EtatConversation())
    assert len(r["trace"]["brouillons"]) == 1 and len(m.recus) == 2          # aucun appel de réécriture
    assert mt.PRECISION_SENS in r["reponse"] and r["trace"]["garantie_metiers"]
    spec = importlib.util.spec_from_file_location("decider_v05", RACINE / "results/demo/2026-10-06-metiers-v05/decider.py")
    dec = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(dec)
    if not dec.BRUT_ONISEP.exists():
        pytest.skip("brut Onisep absent : décideur non joué")
    lecteur = dec.Lecteur(dec.noms_du_brut())
    rendu = dec.rendu_de([{"nom": o["nom"], "texte": o["texte"]} for o in r["trace"]["outils"]])
    assert not any(dec.juger_reponse(r["reponse"], rendu, lecteur).values())


# ── Table fermée de substitutions R2 (validée ligne par ligne par Jarvis le 06/10) ─────────────────────────────────
R2 = json.loads((RACINE / "tests/fixtures/metiers_v05/phrases_r2.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("x", R2["positifs"], ids=lambda x: f"{x['regle']}-{x['id'][-20:]}")
def test_r2_table_substitue_les_phrases_reelles(outils, x):
    texte, subs = vf.substituer_r2(x["phrase"], True, {"met:MET.861"}, outils.lexique_metiers)
    assert texte == x["attendu"] and [s["regle"] for s in subs] == [x["regle"]]
    assert subs[0]["avant"] == x["phrase"].strip() and subs[0]["apres"] == x["attendu"].strip()


@pytest.mark.parametrize("x", R2["negatifs"] + R2["hors_table"], ids=lambda x: x["phrase"][:30])
def test_r2_negations_et_hors_table_intacts(outils, x):
    assert vf.substituer_r2(x["phrase"], True, {"met:MET.861"}, outils.lexique_metiers) == (x["phrase"], [])


def test_r2_conditions_de_la_table(outils, monkeypatch):
    lex = outils.lexique_metiers
    t1 = next(x for x in R2["positifs"] if x["regle"] == "T1")["phrase"]
    assert vf.substituer_r2(t1, False, set(), lex) == (t1, [])          # aucun lien Onisep rendu : pas de T1
    hors = "Ce master est une formation suffisante pour devenir actuaire."
    assert vf.substituer_r2(hors, True, set(), lex) == (hors, [])       # T2 hors contexte Onisep : réécriture
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "r2_sans_substitution")
    assert vf.substituer_r2(t1, True, {"met:MET.861"}, lex) == (t1, [])


def test_r2_pipeline_sans_reecriture_et_trace(outils):
    """Brouillons réels de la passe 1 : Q3.1 (seul motif : « formation suffisante », T2) et Q7.1 (seul motif : le faux
    relevé « pas de relevé des débouchés observés », négation) : plus de réécriture ; la substitution est tracée."""
    from src.v2.pipeline import EtatConversation
    from tests.test_metiers import _pipeline_v2h
    for qid, appel, question in (("Q3", ("metiers", {"mention": "master Mathématiques appliquées, statistique"}),
                                  "Quels métiers après un master Mathématiques appliquées, statistique ?"),
                                 ("Q7", ("metiers", {"id": "mm:1501103J3WM1"}),
                                  "Les diplômés du master Mathématiques et applications de Créteil deviennent-ils ingénieurs ?")):
        t, _ = _tour_passe1(outils, qid, 1)
        p, m = _pipeline_v2h(outils, [("", [appel]), t["brouillons"][0]])
        r = p.repondre(question, EtatConversation())
        assert len(m.recus) == 2 and len(r["trace"]["brouillons"]) == 1, qid
        assert "suffisante" not in r["reponse"] and r["trace"]["garantie_metiers"], qid
    assert [s["regle"] for s in r["trace"].get("substitutions_r2", [])] == []          # Q7 : rien à substituer


def test_r2_metiers_accessibles_jamais_sans_source(outils):
    """Condition 1 de Jarvis : un « métiers accessibles » posé par T1 n'est jamais laissé sans source."""
    from src.v2.pipeline import EtatConversation
    from tests.test_metiers import _pipeline_v2h
    brouillon = "Actuaire est accessible avec ce diplôme, formation minimale. La plupart des débouchés passent par un master."
    p, m = _pipeline_v2h(outils, [("", [("metiers", {"mention": "master Actuariat"})]), brouillon])
    r = p.repondre("Quels métiers après un master Actuariat ?", EtatConversation())
    assert "La plupart des métiers accessibles passent par un master." in r["reponse"]
    assert "Source des métiers cités : Onisep" in r["reponse"] and len(m.recus) == 2
    assert [s["regle"] for s in r["trace"]["substitutions_r2"]] == ["T1"]


# ── Banc final, 1er tour (06/10) : une ligne de liste n'emprunte pas les métiers d'une autre ligne de liste ─────────
FINAL_ARRETE = RACINE / "results/demo/2026-10-06-metiers-v05/reponses_final_arrete_99ebc61e1ee6_passe1.json"


def test_ligne_de_liste_sans_metier_n_emprunte_pas_la_precedente(outils, pipeline):
    t = json.loads(FINAL_ARRETE.read_text(encoding="utf-8"))["conversations"][0]["tours"][0]
    etat, _ = jouer(outils, [(o["nom"], o["arguments"]) for o in t["outils"] if o["nom"] in OUTILS_REJOUES])
    ligne = "- **Master Informatique** : ta licence maths y donne aussi accès (220 masters de cette mention dans ma base)"
    assert ligne in t["brouillons"][0]
    v = pipeline._c5(t["brouillons"][0], etat)
    assert not any(ligne in x["phrase"] for x in v["couples_non_rendus"] + v["attribution_fautive"])
    # Témoins négatifs : les vraies fautes restent rouges.
    q11, etat1 = _tour_passe1(outils, "Q1", 1)
    assert any(x["diplome"] == "master informatique" for x in pipeline._c5(q11["reponse"], etat1)["couples_non_rendus"])
    v = c5(pipeline, outils, APPELS_DS, DS_PROD["reponse"])
    assert any(x["terme"] == "informatique" for x in v["attribution_fautive"])


def test_phrase_suivante_de_la_meme_ligne_emprunte_toujours(outils):
    """Le correctif ne coupe que l'emprunt entre deux lignes : la 2e phrase d'une ligne garde le métier de la 1re."""
    from src.v2 import verificateur as vf
    a = vf.AnalyseC5("Selon l'Onisep :\n- **Actuaire** : métier du risque. Il se prépare après un master.\n"
                     "- **Master Informatique** : accessible aussi.", outils.lexique_metiers, outils.lexique_diplomes)
    i = next(k for k, u in enumerate(a.unites) if u["phrase"].startswith("Il se prépare"))
    j = next(k for k, u in enumerate(a.unites) if "Master Informatique" in u["phrase"])
    assert [m["metier"] for m in a.metiers_de(i)] == ["actuaire"] and not a.metiers_de(j)
