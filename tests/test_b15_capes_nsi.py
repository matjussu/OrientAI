"""B15 (ordre 2026-10-08-0820) : l'étape CAPES externe, section NSI, depuis les licences dont la mention porte
« informatique » ; puis un master M2E propre à cette voie ; puis « professeur/e de collège et de lycée » (MET.51), dont
la voie reliée se dit (arbitrage de Jarvis, 08/10).

Matteo a validé les lignes L6 à L8 et F11 à F19 de `etapes_relevees.csv` (message 11812, recopié le 08/10) : la base
porte l'état relu. Le témoin « avant relecture » remet ces lignes `propose` sur une COPIE (même procédé que
tests/test_couverture_lots12.py). La base est celle de `METIERS_BASE` ; sans le noeud CAPES NSI, les tests qui la lisent
sont ignorés.
"""
from __future__ import annotations

import os
import shutil
import sqlite3
from pathlib import Path

import pytest

from src.collect import graphe_debouches as gd
from src.collect import graphe_metiers as gm
from src.v2 import metiers as mt

RACINE = Path(__file__).resolve().parents[1]
BASE = Path(os.environ.get("METIERS_BASE", RACINE / "data/processed/base_etape_c.sqlite"))
NSI = gm.ETAPES["concours_nsi"]
SECTION_NSI = "section numérique et sciences informatiques"
SECTION_MATHS = "section mathématiques"
LIMITE_MET51 = mt.V06_VOIE_TOUTES.format(reliee=mt.DISCIPLINES_NOM["numerique_sciences_informatiques"])
L6_A_L8 = ("etapes_relevees.csv:L6", "etapes_relevees.csv:L7", "etapes_relevees.csv:L8")


def _base_nsi() -> bool:
    if not BASE.exists():
        return False
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        return con.execute("SELECT 1 FROM noeud WHERE noeud_id = ?", (NSI,)).fetchone() is not None


SANS_BASE = pytest.mark.skipif(not _base_nsi(), reason="base avec l'étape CAPES NSI non construite (METIERS_BASE)")


def lecture(p: Path = BASE) -> sqlite3.Connection:
    return sqlite3.connect(f"file:{p}?mode=ro", uri=True)


def _copie(tmp_path: Path, relue: bool = True, sabotage: str | None = None) -> sqlite3.Connection:
    """Copie de la base ; `relue=False` remet L6 à L8 `propose` (l'état d'avant la réponse de Matteo)."""
    c = tmp_path / f"base_{int(relue)}_{sabotage}.sqlite"
    shutil.copyfile(BASE, c)
    with sqlite3.connect(c) as con:
        if not relue:
            n = con.execute("UPDATE lien SET statut = 'propose', relu_par = NULL, relu_le = NULL WHERE statut = "
                            f"'valide' AND motif IN ({', '.join('?' * len(L6_A_L8))})", L6_A_L8).rowcount
            assert n == 8, "retrait à vide : 6 licences, le M2E et le métier attendus"
        if sabotage:
            gd.saboter(con, sabotage)
    return lecture(c)


def _formation(con, mention: str) -> str:
    return mt.depuis_formation_v06(con, {}, None, mention)[0]


def _metier(con, nom: str) -> str:
    return mt.vers_parcours_v06(con, mt.table_noms(con), nom, None)[0]


# ── Sans base : le périmètre, l'ordre, la mise en garde ─────────────────────────────────────────────────────────
def test_licences_informatique_par_le_mot_de_la_mention():
    mentions = {f"dn:licence:{m}": ("licence", m) for m in (
        "INFORMATIQUE", "INFORMATIQUE MATHEMATIQUES", "INFORMATIQUE SCIENCES DE LA VIE", "DROIT INFORMATIQUE",
        "MATHEMATIQUES ET INFORMATIQUE APPLIQUEES AUX SCIENCES HUMAINES ET SOCIALES",
        "MATHEMATIQUES PHYSIQUE CHIMIE INFORMATIQUE", "MATHEMATIQUES", "ECONOMIE", "SCIENCES DE LA VIE")}
    mentions["dn:master:INFORMATIQUE"] = ("master", "INFORMATIQUE")
    assert gm.licences_informatique(mentions) == sorted(k for k in mentions if k.startswith("dn:licence:")
                                                        and "INFORMATIQUE" in k)
    assert len(gm.licences_informatique(mentions)) == 6


def test_etape_de_la_discipline_du_diplome_d_abord():
    etapes = [("etape:capes_externe:mathematiques",), (NSI,)]
    assert mt._ordre_etapes(etapes, "Informatique")[0][0] == NSI
    assert mt._ordre_etapes(etapes, "Mathématiques")[0][0] == "etape:capes_externe:mathematiques"
    # Deux disciplines dans la mention : l'ordre des identifiants.
    assert mt._ordre_etapes(list(reversed(etapes)), "Informatique Mathématiques")[0][0] == \
        "etape:capes_externe:mathematiques"


def test_mise_en_garde_de_la_section_nsi():
    assert mt._mise_en_garde("Informatique", NSI) == mt.MISE_EN_GARDE_SECTION["numerique_sciences_informatiques"]
    assert mt._mise_en_garde("Mathématiques") == mt.MISE_EN_GARDE_CONCOURS
    assert mt.MISE_EN_GARDE_AUTRE.format(mention="Gestion") in mt._mise_en_garde("Gestion", NSI)


# ── Sur la base : témoins positifs et négatifs ──────────────────────────────────────────────────────────────────
@SANS_BASE
def test_relecture_11812_recopiee_et_rien_de_visible_sans_elle(tmp_path):
    con = lecture()
    assert con.execute("SELECT count(*) FROM lien WHERE vers = ? AND statut = 'valide' AND relu_par = 'Matteo'",
                       (NSI,)).fetchone()[0] == 6
    assert SECTION_NSI in _formation(con, "licence Informatique")
    assert SECTION_NSI not in _formation(_copie(tmp_path, relue=False), "licence Informatique")


@SANS_BASE
def test_licence_informatique_mene_au_capes_nsi_puis_au_capes_de_maths(tmp_path):
    t = _formation(lecture(), "licence Informatique")
    assert SECTION_NSI in t and SECTION_MATHS in t
    assert t.index(SECTION_NSI) < t.index(SECTION_MATHS)
    assert "professeur/e de collège et de lycée" + LIMITE_MET51 in t


@SANS_BASE
def test_licence_mathematiques_sans_capes_nsi(tmp_path):
    t = _formation(lecture(), "licence Mathématiques")
    assert SECTION_MATHS in t and SECTION_NSI not in t
    # Falsification : la licence Mathématiques reliée au CAPES NSI (levier etape_nsi_hors_informatique) se voit.
    assert SECTION_NSI in _formation(_copie(tmp_path, sabotage="etape_nsi_hors_informatique"), "licence Mathématiques")


@SANS_BASE
def test_mention_composee_mene_aux_deux_capes(tmp_path):
    t = _formation(lecture(), "licence Mathématiques et informatique appliquées aux sciences humaines et sociales")
    assert SECTION_NSI in t and SECTION_MATHS in t


@SANS_BASE
def test_professeur_de_college_et_de_lycee_dit_sa_voie(tmp_path, monkeypatch):
    con = lecture()
    t = _metier(con, "professeur/e de collège et de lycée")
    assert SECTION_NSI in t and LIMITE_MET51 in t
    # Falsification : sans le mécanisme de voie (levier voie_toutes_disciplines), la limite disparaît.
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "voie_toutes_disciplines")
    assert LIMITE_MET51 not in _metier(con, "professeur/e de collège et de lycée")


@SANS_BASE
@pytest.mark.parametrize("nom", ["professeur/e de maths ou de physique-chimie", "enseignant/e-chercheur/euse"])
def test_voie_nsi_ne_change_pas_les_metiers_des_maths(nom, tmp_path):
    assert _metier(lecture(), nom) == _metier(_copie(tmp_path, relue=False), nom)
    assert SECTION_NSI not in _metier(lecture(), nom)


def test_f7_voit_la_voie_limitee_de_met51(monkeypatch):
    from src.v2 import verificateur as vf
    couples = {"met:MET.51": [{"via": "Concours externe du CAPES, section numérique et sciences informatiques"}]}
    lexique = {"PROFESSEUR DE COLLEGE ET DE LYCEE": ("met:MET.51", "professeur/e de collège et de lycée")}
    assert vf.voies_reliees(couples, lexique) == {"met:MET.51": {"numerique_sciences_informatiques"}}
    # Falsification : sans la liste des fiches toutes disciplines, F7 ne voit plus la voie de MET.51.
    monkeypatch.setattr(mt, "TOUTES_DISCIPLINES", set())
    assert vf.voies_reliees(couples, lexique) == {}
