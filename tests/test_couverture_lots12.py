"""Couverture, lots 1 et 2 (ordre 2026-10-07-1611, `docs/couverture/CONCEPTION-lots-1-2.md`, section 5, critère 3) :
témoins positifs et négatifs sur la base construite, et règle de la table de correspondance santé.

Identifiants relevés par requête sur la base fd3bd2fd7032 (07/10), jamais tapés de mémoire. Depuis la relecture de Matteo
(11782, 11784, recopiée par docs/couverture/relecture_11784.py), la base porte l'état relu ; le témoin négatif retire la
relecture d'un diplôme sur une COPIE (même procédé que tests/test_metiers.py).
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


def non_relue(tmp_path: Path, noeud: str) -> sqlite3.Connection:
    """Copie où la relecture d'un diplôme est retirée : ses liens de fiches (releve_de) et de métiers (accessible_avec)
    repassent `propose`, l'état d'avant la réponse de Matteo."""
    c = tmp_path / "base.sqlite"
    shutil.copyfile(BASE, c)
    with sqlite3.connect(c) as con:
        con.execute("UPDATE lien SET statut = 'propose', relu_par = NULL, relu_le = NULL WHERE statut = 'valide' "
                    "AND ((nature = 'releve_de' AND vers = ?) OR (nature = 'accessible_avec' AND de = ?))",
                    (noeud, noeud))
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
    assert metier in metiers_de_fiche(lecture(BASE), fiche)
    assert metier not in metiers_de_fiche(non_relue(tmp_path, noeud), fiche), "propose : rien d'exposé sans relecture"


@SANS_BASE
def test_retraits_de_11784_non_rendus():
    con = lecture(BASE)
    for de, met in (("dn:diplome_etat:INFIRMIER", "met:MET.7819"), ("dn:licence:LETTRES", "met:MET.44")):
        assert con.execute("SELECT statut, relu_par FROM lien WHERE de = ? AND vers = ? AND nature = 'accessible_avec'",
                           (de, met)).fetchone() == ("rejete", "Matteo")
        assert con.execute("SELECT count(*) FROM metier_lu WHERE de = ? AND metier = ?", (de, met)).fetchone() == (0,)
    assert "infirmier/ère" in metiers_de_fiche(con, "psup:23015")       # le reste du diplôme est rendu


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
    # psup:10451 (AES) servait ici jusqu'au lot 1 éco-gestion, qui la range en éco-gestion (fil étendu) ; remplacée par
    # une licence STAPS, hors des périmètres maths, info et éco (mesure du 22/10 : aucun lien de mention, avant comme après).
    "psup:10924",
])
def test_hors_perimetre_non_rattache_a_l_informatique(fiche):
    con = lecture(BASE)
    assert con.execute("SELECT count(*) FROM lien WHERE de = ? AND vers LIKE 'dn:licence:%'", (fiche,)).fetchone() \
        == (0,)


@SANS_BASE
def test_double_llcer_hors_annexe_reste_en_alarme():
    import json
    con = lecture(BASE)
    # Relecture L3 (13655, « ok pour tes recos », recopiée au lot L4) : le double LLCER-Informatique est relié par ses deux
    # mentions (alias de l'annexe et seconde mention), validées. Base P2 (7bcdbbe0b031, 29/10, B246).
    assert {r[0] for r in con.execute("SELECT relu_par FROM lien WHERE de = 'psup:24026' AND vers LIKE 'dn:%' AND "
                                     "statut = 'valide'")} == {"Matteo (13655)", "Matteo (13655, « ok pour tes recos », relayé par Jarvis)"}
    comptes = json.loads(con.execute("SELECT valeur FROM meta WHERE cle = 'fil_maths'").fetchone()[0])["comptes"]
    # Train P1 (B219) : 584 alarmes sur la base L3 (d85f7f1d4d0c ; 1 sur la v2p), compte de la construction, non
    # décomposé ici (les alarmes ne sont pas gardées dans la base). RAPPORT-L3, section 3, mesure 570 licences simples
    # dont la mention n'a pas la graphie de l'annexe (B213) ; l'écart de 14 n'est pas expliqué (à vérifier). Le double
    # LLCER reste sans lien (assertion d'au-dessus).
    # Base P2 (7bcdbbe0b031, 29/10, B246) : 86 (alias de mention de l'annexe relus en 13655, recopiés au lot L4) ; compte de la construction (meta).
    # Train 1 (catalogue 2026, mesuré le 17/11 contre la base v2t) : 212 = 86 - 4 sorties + 126 licences « Professorat des
    # écoles » neuves (aucune ligne côté licence dans l'annexe de l'arrêté du 29/06/2026,
    # data/reference/debouches/sources/compat_licence_master_2026.csv : la mention n'y figure que côté master, M2E) + 4
    # licences STAPS « portail » neuves (l'annexe nomme les STAPS par parcours ; 82 STAPS sans mention sur les deux bases,
    # 4 sorties remplacées par 4 neuves) ; B469.
    assert comptes["licences_sans_mention_annexe"] == 212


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
    # B15 (ordre 2026-10-08-0820, relu en 11812) : seul le CAPES NSI part aussi de l'affichage info, et seulement d'une
    # licence dont la mention porte « informatique ».
    con = lecture(BASE)
    nsi = gm.ETAPES["concours_nsi"]
    # B201 (13739) : seul le CRPE part aussi d'un master hors des maths, la mention MEEF 1er degré (vérifiée plus bas).
    crpe = gm.ETAPES["crpe"]
    departs = {r[0] for r in con.execute("SELECT DISTINCT de FROM etape_lue WHERE type_de = 'diplome_national' AND "
                                         "vers NOT IN (?, ?)", (nsi, crpe))}
    maths = {r[0] for r in con.execute(
        "SELECT DISTINCT l.vers FROM lien_lu l WHERE l.nature = 'releve_de' AND l.de IN "
        "(SELECT id FROM rangement_lu WHERE role = 'principal' AND cle = 'maths')")}
    maths |= {r[0] for r in con.execute(
        f"SELECT DISTINCT vers FROM lien_lu WHERE nature = 'compatible_reglementaire' AND de IN "
        f"({', '.join('?' * len(maths))})", sorted(maths))}
    assert departs and departs <= maths, sorted(departs - maths)
    vers_crpe = {r[0] for r in con.execute("SELECT de FROM etape_lue WHERE vers = ?", (crpe,))}
    assert vers_crpe and all(gm.MENTION_MEEF_1 in d for d in vers_crpe), vers_crpe
    vers_nsi = {r[0] for r in con.execute("SELECT de FROM etape_lue WHERE vers = ?", (nsi,))}
    assert vers_nsi and vers_nsi == set(gm.licences_informatique({d: ("licence", d.split(":", 2)[2]) for d in vers_nsi}))
    assert not any(d.split(":")[1] in ("diplome_etat", "certificat_capacite", "dts", "bts") for d in departs | vers_nsi)


# ── Règle de la table de correspondance ────────────────────────────────────────────────────
def _table() -> list[dict]:
    with cs.TABLE.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh, delimiter=";"))


def test_table_une_for_par_filiere_et_variantes_ecartees():
    t = _table()
    assert len(t) == 14 and len({x["FOR"] for x in t}) == 14
    assert {(x["statut"], x["relu_par"], x["message"]) for x in t} == {("valide", "Matteo", "11782, 11784")}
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


def test_relecture_11784_recopiee():
    from src.collect import graphe_fil_maths as fil
    refs = gm.ReferencesMetiers.charger()
    assert len([x for x in refs.relecture.values() if x["message"] == "11782, 11784"]) == 21
    assert {(m, x["statut"]) for (_, m), x in refs.decides.items() if x["message"] == "11782, 11784"} == {
        ("met:MET.7819", "rejete"), ("met:MET.44", "rejete")}
    f = fil.ReferencesFil.charger()
    assert {(x["perimetre"], x["relu_par"]) for x in f.relues["paysage_mention_master"]} == {
        ("maths", "Matteo (11360)"), ("info", "Matteo (11784)"), ("eco_gestion", "Matteo (13521)"),   # 13521 : 26/10
        # Relectures 13645 (27/10) : les domaines neufs des masters du lot L2, en une ligne.
        ("arts,droit,ingenieur,lettres_com,physique_chimie,sciences_humaines,sport,vie,enseignement", "Matteo (13645)")}
    d = [x for x in f.decides.values() if x["relu_par"] == "Matteo (11784)"]
    assert len(d) == 10 and sum(x["statut"] == "rejete" for x in d) == 6
