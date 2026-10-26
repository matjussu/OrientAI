"""Contrats C1 à C4 de la refonte Clairière, côté moteur : les vecteurs partagés avec le site (docs/clairiere/vecteurs/)
rejoués `entree -> trame`. Le site rejoue les mêmes fichiers `trame -> affichage` ; l'accord des deux dépôts tient aux
empreintes épinglées ici et dans le test du site.

Levier de falsification (règle 9) : CLAIRIERE_SABOTAGE_TEST=texte change une chaîne de la constante CRISE avant
comparaison ; =vecteur fait lire une copie modifiée du vecteur. Chacun doit rougir le test qu'il vise.
"""
from __future__ import annotations

import copy
import hashlib
import json
import os
import sqlite3
from pathlib import Path
from typing import get_args

import pytest

from src.api import clairiere
from src.v2 import routeur
from src.v2.outils import TypeFormationEco

RACINE = Path(__file__).resolve().parents[2]
VECTEURS = RACINE / "docs/clairiere/vecteurs"
# Empreintes du site (docs/refonte-clairiere/contrats/vecteurs/empreintes.json, OrientAI_Platform). Changer un vecteur
# est un changement de contrat : les deux dépôts changent cette table ensemble.
EMPREINTES = {
    "C1-crise.json": "de0bc4ecd9a61404a59d341edbc79fb2da46bbbd19e242cf2d6a56dca7ba33c2",
    "C2-aide.json": "fc0603ac3f9899a05d4ff3800cad0f22ba72b930cb15e5aadc083e16ca7b1ea1",
    "C3-signalements.json": "fbb5bb32c960e8ce9c1b0945c89292f302664da84045724c564f9031f1c0ed4b",
    "C4-verifie.json": "27bebd6f7bbb8f652144b30ecc2b2848b1c21ec37e0dfc92831a765cfbfc3ddb",
}
SABOTAGE = os.environ.get("CLAIRIERE_SABOTAGE_TEST")


def vecteurs(nom: str) -> dict:
    v = json.loads((VECTEURS / nom).read_text(encoding="utf-8"))
    if SABOTAGE == "vecteur" and nom == "C1-crise.json":
        v["vecteurs"][0]["trame"]["done"]["crise"]["numeros"][0]["numero"] = "17"
    return {x["id"]: x for x in v["vecteurs"]}


def test_les_copies_sont_celles_du_contrat():
    lues = json.loads((VECTEURS / "empreintes.json").read_text(encoding="utf-8"))
    assert lues == EMPREINTES
    for nom, sha in EMPREINTES.items():
        assert hashlib.sha256((VECTEURS / nom).read_bytes()).hexdigest() == sha, nom


# ───────────────────────────── C1 ─────────────────────────────

def test_c1_crise_structuree():
    v = vecteurs("C1-crise.json")["C1-01"]
    trace = {"filtre": {"label": v["entree"]["routage"]["label"]}, "court_circuit": True}
    c = clairiere.crise(trace)
    if SABOTAGE == "texte":
        c["titre"] = c["titre"] + "."
    assert c == v["trame"]["done"]["crise"]
    # Le token reste URGENT_RESPONSE : l'introduction structurée en est le premier paragraphe, texte inchangé.
    assert v["trame"]["token"].startswith(c["intro"])


@pytest.mark.parametrize("vid", ["C1-02", "C1-03"])
def test_c1_court_circuit_sans_crise(vid):
    v = vecteurs("C1-crise.json")[vid]
    assert clairiere.crise({"filtre": {"label": v["entree"]["routage"]["label"]}, "court_circuit": True}) is None
    assert "crise" in v["trame"]["absents"]


def test_c1_constante_non_partagee():
    """La crise rendue est une copie : la modifier ne touche pas la constante (une trame ne fuit pas dans l'autre)."""
    c = clairiere.crise({"filtre": {"label": "urgent"}})
    c["numeros"][0]["numero"] = "x"
    assert clairiere.CRISE["numeros"][0]["numero"] == "15"


# ───────────────────────────── C2 ─────────────────────────────

@pytest.mark.parametrize("vid", ["C2-01", "C2-02", "C2-03", "C2-04"])
def test_c2_aide(vid):
    v = vecteurs("C2-aide.json")[vid]
    e = v["entree"]
    # Le texte et le champ existants viennent du routeur de prod, inchangé : le vecteur décrit bien la prod.
    assert routeur.placer_aide(e["reponse"], e["niveau"], e["encart"], e["registre"]) == v["trame"]["token"]
    existant = routeur.champ_aide(e["niveau"], e["encart"], e["registre"])
    attendu = v["trame"]["done"]["aide"]
    assert clairiere.aide(existant) == attendu
    if attendu:
        # Ajouts seulement : chaque clé existante garde sa valeur.
        assert {k: attendu[k] for k in existant} == existant
    for absent in v["trame"].get("absents", []):
        assert absent.split(".")[1] not in (attendu or {})


# ───────────────────────────── C3 ─────────────────────────────

def test_c3_tour_id():
    v = vecteurs("C3-signalements.json")["C3-01"]
    tour = v["trame"]["done"]["tour_id"]
    out = clairiere.champs({}, None, {"chiffres_verifies": 0}, tour, None, None)
    assert out["tour_id"] == tour


# ───────────────────────────── C4 ─────────────────────────────

def _base(fiches: list[dict]) -> sqlite3.Connection:
    """Doublure de la base C : les colonnes que lisent forme.fiche et clairiere._session, remplies depuis le vecteur."""
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE formation (id, espace, identifiant_source, intitule, specialite, etablissement, uai, "
                "apprentissage, lien_officiel, type, type_libelle, domaine)")
    con.execute("CREATE TABLE lieu (id, commune, rang)")
    con.execute("CREATE TABLE valeur (id, session, source_id)")
    for f in fiches:
        plateforme, annee = f["session"].split(" ")
        espace = "mm" if plateforme == "MonMaster" else "psup"
        con.execute("INSERT INTO formation VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                    (f["id"], espace, None, f["formation"], None, f["etablissement"], None, 0, None, None, None, None))
        con.execute("INSERT INTO lieu VALUES (?,?,0)", (f["id"], f["commune"]))
        con.execute("INSERT INTO valeur VALUES (?,?,?)", (f["id"], annee, f"{plateforme.lower()}_{annee}"))
        con.execute("INSERT INTO valeur VALUES (?,?,?)", (f["id"], str(int(annee) + 1), "page_publique_parcoursup"))
    return con


def _trace_c4(v: dict) -> tuple[dict, dict]:
    ver = v["trame"]["done"]["verification"]
    corpus = {f"p{i}": {"organisme": p["provenance"], "titre_page": p["titre"], "url": p["lien"]}
              for i, p in enumerate(ver["pages"])}
    trace = {"designees": [f["id"] for f in ver["fiches_lues"]],
             "sources_procedures": [{"source_id": f"p{i}", "url": p["lien"]} for i, p in enumerate(ver["pages"])],
             "outils": [], "etapes_detail": []}
    for n, r in enumerate(ver["recherches_vides"], 1):
        trace["outils"].append({"nom": r["outil"], "arguments": r["filtres"], "execute": True,
                                "meta": {"nb_resultats": 0}, "erreur": None})
        trace["etapes_detail"].append({"n": n, "outil": r["outil"], "trouve": 0, "erreur": None})
    return trace, corpus


@pytest.mark.parametrize("vid", ["C4-01", "C4-02"])
def test_c4_listes(vid):
    v = vecteurs("C4-verifie.json")[vid]
    ver = v["trame"]["done"]["verification"]
    trace, corpus = _trace_c4(v)
    comptes = {k: ver[k] for k in ("chiffres_verifies", "fiches", "pages_procedure", "ouvrir")}
    out = clairiere.verification(comptes, trace, _base(ver["fiches_lues"]), corpus)
    assert out == ver
    assert len(out["fiches_lues"]) == ver["fiches"] and len(out["pages"]) == ver["pages_procedure"]


def test_c4_repli_sans_base():
    v = vecteurs("C4-verifie.json")["C4-R1"]
    ver = v["trame"]["done"]["verification"]
    assert clairiere.verification(ver, {}, None, None) == ver


def test_c4_recherche_vide_ignore_plafond_et_lecture_office():
    """Un appel refusé au plafond ou une lecture d'office n'a pas d'étape : il ne décale pas l'appariement."""
    args = {"types": ["but"], "filieres": ["Informatique"], "apprentissage": True,
            "pres_de": {"commune": "Roubaix", "rayon_km": 30}}
    trace = {"outils": [{"nom": "chercher_formations", "arguments": {"types": ["bts"]}, "execute": True,
                         "meta": {"nb_resultats": 4}, "erreur": None},
                        {"nom": "chercher_formations", "arguments": "{}", "execute": False, "erreur": "plafond"},
                        {"nom": "lire_fiche", "arguments": {}, "execute": True, "par_le_code": True, "meta": {}},
                        {"nom": "chercher_formations", "arguments": args, "execute": True,
                         "meta": {"nb_resultats": 0}, "erreur": None}],
             "etapes_detail": [{"n": 1, "outil": "chercher_formations", "trouve": 4},
                               {"n": 2, "outil": "chercher_formations", "trouve": 0}]}
    r = clairiere.recherches_vides(trace)
    assert [x["filtres"] for x in r] == [args]
    assert r[0]["libelle"] == "BUT informatique en apprentissage, à moins de 30 km de Roubaix"


@pytest.mark.parametrize("args, attendu", [
    ({"types": ["licence"], "filieres": ["Mathématiques"]}, "Licence mathématiques"),
    ({"types": ["bts"], "departements": ["59"]}, "BTS, dans le département 59"),
    ({"types": ["ifsi"], "communes": ["Rodez", "Albi"]}, "IFSI, à Rodez, Albi"),
    ({"types": ["but"], "taux_acces_min": 50}, None),            # filtre que le libellé ne sait pas dire
    ({"types": ["inconnu"]}, None),                               # type sans libellé : jamais un code brut
])
def test_c4_libelle(args, attendu):
    assert clairiere.libelle_recherche("chercher_formations", args) == attendu


def test_c4_note_sans_apprentissage():
    assert clairiere.note_recherche({"types": ["but"]}) == "Aucune formation dans nos données."


def test_c4_un_libelle_par_type_filtrable():
    assert set(clairiere.TYPES_SINGULIER) == set(get_args(TypeFormationEco))     # v2n (lot 1 éco-gestion) : « dcg »


# ───────────────────────────── ajouts seulement ─────────────────────────────

def test_champs_ne_retirent_ni_ne_modifient_rien():
    existante = {"etapes": [], "chiffres_verifies": 2, "fiches": 0, "pages_procedure": 0, "ouvrir": False}
    aide = routeur.champ_aide("leger", "doux", "tu")
    out = clairiere.champs({"filtre": {"label": "in_scope"}}, copy.deepcopy(aide), copy.deepcopy(existante), "r1",
                           None, None)
    assert out["verification"] == existante and out["aide"] == aide and "crise" not in out
