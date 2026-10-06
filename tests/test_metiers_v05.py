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
    assert len(compat) == 5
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
                      "Science des données"}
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
    r = _appel(outils, mention="licence Sciences biomédicales")
    assert "Source : Onisep" not in r.texte and "Source : Ministère de l'Éducation nationale" in r.texte
    assert "Source : Onisep" in _appel(outils, mention="licence Mathématiques").texte
