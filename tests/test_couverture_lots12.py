"""Couverture, lots 1 et 2 (ordre 2026-10-07-1611, `docs/couverture/CONCEPTION-lots-1-2.md`, section 5, critère 3) :
témoins positifs et négatifs sur la base construite, et règle de la table de correspondance santé.

Identifiants relevés par requête sur la base fd3bd2fd7032 (07/10), jamais tapés de mémoire. Les témoins qui demandent
l'état relu le simulent sur une COPIE (même procédé que tests/test_metiers.py) : la relecture de Matteo n'a pas eu lieu.
"""
from __future__ import annotations

import csv
import os
import shutil
import sqlite3
from pathlib import Path

import pytest

from src.collect import correspondance_sante as cs
from src.collect import graphe_metiers as gm

RACINE = Path(__file__).resolve().parents[1]
BASE = Path(os.environ.get("METIERS_BASE", RACINE / "data/processed/base_etape_c.sqlite"))
SIMULATION = "simulation-test"


def _base_sante() -> bool:
    if not BASE.exists():
        return False
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        return con.execute("SELECT 1 FROM lien WHERE regle_id = 'correspondance_for_sante_2026' LIMIT 1").fetchone() \
            is not None


def _brut_onisep() -> bool:
    from src.collect.sources_officielles import SOURCES
    return (RACINE / SOURCES[gm.SOURCE_FICHES].chemin).exists()


SANS_BASE = pytest.mark.skipif(not _base_sante(), reason="base des lots 1-2 non construite (METIERS_BASE)")
SANS_BRUT = pytest.mark.skipif(not _brut_onisep(), reason="brut Onisep absent (hors git)")


def lecture(p: Path) -> sqlite3.Connection:
    return sqlite3.connect(f"file:{p}?mode=ro", uri=True)


def relue(tmp_path: Path, noeud: str) -> sqlite3.Connection:
    """Copie où les deux relectures d'un diplôme sont simulées : sa ligne de table (liens releve_de des fiches) et sa
    ligne de relecture des métiers (liens accessible_avec)."""
    c = tmp_path / "base.sqlite"
    shutil.copyfile(BASE, c)
    with sqlite3.connect(c) as con:
        con.execute("UPDATE lien SET statut = 'valide', relu_par = ?, relu_le = '2026-10-07' WHERE statut = 'propose' "
                    "AND ((nature = 'releve_de' AND vers = ?) OR (nature = 'accessible_avec' AND de = ?))",
                    (SIMULATION, noeud, noeud))
    return lecture(c)


def metiers_de_fiche(con: sqlite3.Connection, fiche: str) -> set[str]:
    """Métiers exposés d'une fiche : son diplôme lu (lien_lu) puis les métiers de ce diplôme (metier_lu)."""
    return {r[0] for r in con.execute("SELECT m.libelle_metier FROM lien_lu l JOIN metier_lu m ON m.de = l.vers "
                                      "WHERE l.de = ? AND l.nature = 'releve_de'", (fiche,))}


# ── Témoins positifs ───────────────────────────────────────────────────────────────────────
@SANS_BASE
@pytest.mark.parametrize("fiche, noeud, metier", [
    ("psup:23015", "dn:diplome_etat:INFIRMIER", "infirmier/ère"),                 # IFSI
    ("psup:10658", "dn:bts:DIETETIQUE ET NUTRITION", "diététicien/ne"),         # BTS diététique et nutrition
])
def test_sante_atteint_son_metier_apres_relecture_seulement(fiche, noeud, metier, tmp_path):
    assert metier not in metiers_de_fiche(lecture(BASE), fiche), "propose : rien d'exposé avant la relecture"
    assert metier in metiers_de_fiche(relue(tmp_path, noeud), fiche)


@SANS_BASE
def test_licence_informatique_atteint_developpeur():
    # Mention relue par Matteo avant le lot (metier_lu inchangé, audit du 07/10) : la licence simple y entre par F1.
    con = lecture(BASE)
    assert con.execute("SELECT regle_id FROM lien_lu WHERE de = 'psup:10203' AND vers = 'dn:licence:INFORMATIQUE'"
                       ).fetchone() == ("mention_licence_annexe_2026",)
    assert "développeur/euse informatique" in metiers_de_fiche(con, "psup:10203")


# ── Témoins négatifs ───────────────────────────────────────────────────────────────────────
@SANS_BASE
@pytest.mark.parametrize("fiche", [
    "psup:26855",       # LAS de filière Informatique (rangée en santé) : lot PASS/LAS
    "psup:10451",       # licence Administration économique et sociale, hors des périmètres maths et info
])
def test_hors_perimetre_non_rattache_a_l_informatique(fiche):
    con = lecture(BASE)
    assert con.execute("SELECT count(*) FROM lien WHERE de = ? AND vers LIKE 'dn:licence:%'", (fiche,)).fetchone() \
        == (0,)


@SANS_BASE
def test_double_llcer_hors_annexe_reste_en_alarme():
    import json
    con = lecture(BASE)
    assert con.execute("SELECT count(*) FROM lien WHERE de = 'psup:24026' AND vers LIKE 'dn:%'").fetchone() == (0,)
    comptes = json.loads(con.execute("SELECT valeur FROM meta WHERE cle = 'fil_maths'").fetchone()[0])["comptes"]
    assert comptes["licences_sans_mention_annexe"] == 1


@SANS_BASE
def test_pratique_avancee_jointe_a_rien():
    con = lecture(BASE)
    for fo in ("FOR.6592", "FOR.7664"):        # infirmier en pratique avancée, de bloc opératoire : autres diplômes
        assert con.execute("SELECT count(*) FROM identifiant WHERE valeur = ?", (fo,)).fetchone() == (0,)
        assert con.execute("SELECT count(*) FROM lien WHERE preuve LIKE ?", (f"%{fo} %",)).fetchone() == (0,)


@SANS_BASE
def test_etapes_partent_des_seules_mentions_du_perimetre_maths():
    # Les étapes relues (etapes_relevees.csv) portent sur les mentions du fil des maths. Une licence Informatique
    # simple atteint le CAPES de maths par dn:licence:INFORMATIQUE, mention déjà du fil en prod (doubles Maths-Info)
    # et lien relu inchangé (etape_lue identique, audit du 07/10) ; aucune étape ne part d'une mention que seul
    # l'élargissement atteint, ni d'un diplôme de santé.
    con = lecture(BASE)
    departs = {r[0] for r in con.execute("SELECT DISTINCT de FROM etape_lue WHERE type_de = 'diplome_national'")}
    maths = {r[0] for r in con.execute(
        "SELECT DISTINCT l.vers FROM lien_lu l WHERE l.nature = 'releve_de' AND l.de IN "
        "(SELECT id FROM rangement_lu WHERE role = 'principal' AND cle = 'maths')")}
    maths |= {r[0] for r in con.execute(
        f"SELECT DISTINCT vers FROM lien_lu WHERE nature = 'compatible_reglementaire' AND de IN "
        f"({', '.join('?' * len(maths))})", sorted(maths))}
    assert departs and departs <= maths, sorted(departs - maths)
    assert not any(d.split(":")[1] in ("diplome_etat", "certificat_capacite", "dts", "bts") for d in departs)


# ── Règle de la table de correspondance ────────────────────────────────────────────────────
def _table() -> list[dict]:
    with cs.TABLE.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh, delimiter=";"))


def test_table_une_for_par_filiere_et_variantes_ecartees():
    t = _table()
    assert len(t) == 14 and len({x["FOR"] for x in t}) == 14 and all(x["statut"] == "propose" for x in t)
    assert sum(int(x["fiches"]) for x in t) == 640
    fors = {x["FOR"] for x in t}
    assert {"FOR.1112", "FOR.6827"} <= fors                                    # manipulateur : D.E et DTS
    assert not fors & {"FOR.6592", "FOR.6593", "FOR.6594", "FOR.6595", "FOR.8203", "FOR.7664"}   # IPA, IBODE


@SANS_BRUT
def test_regle_meme_type_memes_mots():
    s = gm.Sources.charger()
    filiere = {x["FOR"]: x["filiere"] for x in _table()}       # filières lues dans la table, jamais tapées

    def meme(filiere_de: str, fo: str) -> bool:
        lib = cs.norme(s.for_libelle[fo])
        return cs.mots(cs.specialite("diplome_etat", cs.norme(filiere[filiere_de]), 0)) \
            == cs.mots(cs.specialite("diplome_etat", lib, 1))

    assert meme("FOR.1112", "FOR.1112")                        # D.E manipulateur/trice
    assert meme("FOR.2378", "FOR.2378")                        # D.E infirmier
    assert not meme("FOR.2378", "FOR.7664")                    # bloc opératoire
    assert not meme("FOR.2378", "FOR.6592")                    # pratique avancée
