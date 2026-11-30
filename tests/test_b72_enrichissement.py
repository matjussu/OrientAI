"""B72 (ordre 2026-10-13-0836, go de Jarvis) : mots de discipline des diplômes de santé intitulés par leur métier, lus par
la recherche par intitulé. Mesures et conception : docs/couverture/b72/ (MESURE-B72.md, PHASE1-enrichissement.md).

Sans base : le fichier dérivé (chaque mot a sa source, aucun code Formacode hors de la liste blanche). Sur la base
(ignorés si elle est absente, donc en CI) : tableau d'accès, V-SAN-06.0, faux voisins, départage littéral. Chaque
garantie a son levier (ORIENTIA_SABOTAGE_V2 : `enrichissement_ignore`, `litteral_apres`) et le test qui rougit sous lui.

Comptes relevés le 13/10 sur la base 9b47dad5f5e5 (docs/couverture/b72/out/).
"""
from __future__ import annotations

import json
import os
import sqlite3
from pathlib import Path

import pytest

from src.collect import enrichissement_recherche as er
from src.v2 import outils as o

RACINE = Path(__file__).resolve().parents[1]
BASE = Path(os.environ.get("METIERS_BASE", RACINE / "data/processed/base_etape_c.sqlite"))
FICHIER = json.loads((RACINE / "src/v2" / er.NOM).read_text(encoding="utf-8"))
MONTPELLIER = json.dumps({"commune": "Montpellier", "rayon_km": 150})


# ── Sans base ─────────────────────────────────────────────────────────────────────────────
def test_chaque_mot_a_sa_source_et_aucun_code_hors_liste_blanche():
    assert FICHIER["liste_blanche_formacode"] == list(er.FORMACODES) and len(er.FORMACODES) == 6
    assert FICHIER["groupes"], "fichier vide : une preuve sur zéro groupe ne prouve rien"
    for g in FICHIER["groupes"]:
        assert g["mots"] and g["intitules"]
        s = g["source"]
        if s["type"] == "formacode":
            assert s["formacode"] in er.FORMACODES and s["rncp"] and s["libelle"] == g["mots"]
        else:
            assert s == {**s, "type": "filiere_parcoursup", "filiere": "IFSI"} and g["mots"] == "soins infirmiers"
    assert {g["source"].get("formacode") for g in FICHIER["groupes"]} - {None} == set(er.FORMACODES)


def test_index_lit_le_fichier_et_rien_d_autre():
    assert "orthophonie" in o.ENRICHISSEMENT["Certificat de capacité d'Orthophoniste"]
    assert o.ENRICHISSEMENT["D.E Infirmier"] == "soins infirmiers"
    assert set(o.ENRICHISSEMENT) == {i for g in FICHIER["groupes"] for i in g["intitules"]}


def test_leviers_enregistres():
    assert {"enrichissement_ignore", "litteral_apres"} <= set(o.SABOTAGES)


# ── Sur la base ───────────────────────────────────────────────────────────────────────────
sur_base = pytest.mark.skipif(not BASE.exists(), reason="base C absente (hors git)")


@pytest.fixture(scope="module")
def v2i():
    x = o.Outils(chemin_base=BASE, conversation=True, fil=True)
    x.activer_metiers(v06=True)
    return x


@pytest.fixture
def levier(monkeypatch):
    return lambda nom: monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", nom)


@pytest.fixture(scope="module")
def diplome():
    con = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) if BASE.exists() else None
    return lambda motif: {i for (i,) in con.execute("SELECT id FROM formation WHERE intitule LIKE ?", (motif,))}


def _chercher(x, **a):
    r = x.executer("chercher_formations", a)
    assert r.erreur is None, r.erreur
    return r


# Discipline, motif de l'intitulé du diplôme, fiches du diplôme rendues (limite 20), mesurées le 13/10.
# Train 1 (catalogue 2026, mesuré le 17/11 contre la base v2t) : ergothérapie et orthoptie 16 -> 17, la licence
# psup:36394 (sortie du catalogue 2026) quitte les 20 premiers et laisse entrer psup:26286 et psup:39660 (diplômes).
ACCES = [("orthophonie", "%Orthophoniste%", 19), ("ergothérapie", "%Ergoth_rapeute%", 17),
         ("psychomotricité", "%Psychomotricien%", 20), ("orthoptie", "%Orthoptiste%", 17),
         ("podologie", "%P_dicure-Podologue%", 14), ("audioprothèse", "%Audioproth_siste%", 11)]


@sur_base
@pytest.mark.parametrize("mot,motif,n", ACCES)
def test_la_discipline_trouve_son_diplome(v2i, diplome, mot, motif, n):
    assert len(set(_chercher(v2i, intitule_contient=mot).ids) & diplome(motif)) == n


@sur_base
@pytest.mark.parametrize("mot,motif,n", ACCES)
def test_levier_enrichissement_ignore_fait_rougir_l_acces(v2i, diplome, levier, mot, motif, n):
    levier("enrichissement_ignore")
    assert len(set(_chercher(v2i, intitule_contient=mot).ids) & diplome(motif)) == 0     # l'état de main


@sur_base
@pytest.mark.parametrize("mot", ["soins infirmiers", "infirmiers"])
def test_soins_infirmiers_couvre_les_ifsi(v2i, levier, mot):
    # 344 sur la v2t ; train 1 (catalogue 2026, mesuré le 17/11) : 338 = - 8 IFSI sorties du catalogue 2026 (7 « D.E
    # Infirmier », 1 « réservé aux personnes en situation de handicap ») + 2 neuves.
    assert _chercher(v2i, intitule_contient=mot).meta["nb_resultats"] == 338
    levier("enrichissement_ignore")
    assert _chercher(v2i, intitule_contient=mot).meta["nb_resultats"] == 0


@sur_base
def test_v_san_06_rend_le_cco_de_montpellier(v2i, levier):
    """Rejeu exact de l'appel du banc de recette v2i (V-SAN-06.0)."""
    assert "psup:28053" in _chercher(v2i, intitule_contient="orthophonie", pres_de=MONTPELLIER).ids
    levier("enrichissement_ignore")
    assert _chercher(v2i, intitule_contient="orthophonie", pres_de=MONTPELLIER).ids == ["psup:4591"]


@sur_base
@pytest.mark.parametrize("sonde", ["psychologie", "psychologie cognitive", "prévention", "encadrement", "santé",
                                   "analyse médicale", "mathématiques", "informatique"])
def test_faux_voisins_inchanges(v2i, levier, monkeypatch, sonde):
    """Les codes Formacode génériques sont hors liste blanche : une sonde sur eux rend exactement ce que rend main
    (phase 1, section 3 : la variante A ajoutait 11 audioprothésistes à « psychologie », 54 fiches à « prévention »)."""
    avec = _chercher(v2i, intitule_contient=sonde)
    levier("enrichissement_ignore")
    sans = _chercher(v2i, intitule_contient=sonde)
    assert (avec.texte, avec.ids, avec.meta) == (sans.texte, sans.ids, sans.meta)


@sur_base
def test_litteral_avant_enrichissement_chercher(v2i, levier):
    """« orthophonie » sans lieu : 23 fiches pour 20 rendues ; la seule correspondance littérale (la licence de
    préparation psup:4591) reste rendue, en tête."""
    r = _chercher(v2i, intitule_contient="orthophonie")
    assert r.meta["nb_resultats"] == 24 and r.ids[0] == "psup:4591"   # 23 sur la v2t ; train 1 : + 1 CCO neuve (17/11)
    levier("litteral_apres")
    # B722 (29/11) : la liste est rangée par places ; sans le départage littéral, psup:4591 (45 places) n'est plus en
    # tête (le CCO psup:26345, 136 places, y passe ; relevé du 29/11 sur la base servie). Avant B722, le témoin était
    # « absente des 20 », vrai par l'ordre des ids seul (« psup:4591 » rangé après les « psup:2... » en chaîne).
    assert _chercher(v2i, intitule_contient="orthophonie").ids[0] != "psup:4591"


@sur_base
def test_litteral_avant_enrichissement_trouver(v2i, levier):
    """« ISRP psychomotricité » : les instituts qui portent « psychomotricité » dans leur nom passent avant les fiches
    trouvées par le seul mot de discipline (phase 1, section 4 : trois d'entre eux sortaient de la limite de 10)."""
    nommes = {"psup:26458", "psup:33272", "psup:38962"}
    assert nommes <= set(v2i.executer("trouver_formation", {"texte": "ISRP psychomotricité"}).ids)
    levier("litteral_apres")
    assert not nommes <= set(v2i.executer("trouver_formation", {"texte": "ISRP psychomotricité"}).ids)


@sur_base
def test_fichier_conforme_a_la_base():
    """Chaque intitulé du fichier existe dans la base avec le nombre de fiches relevé par le script."""
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        for g in FICHIER["groupes"]:
            for intitule, n in g["intitules"].items():
                assert con.execute("SELECT COUNT(*) FROM formation WHERE intitule = ?", (intitule,)).fetchone()[0] == n
