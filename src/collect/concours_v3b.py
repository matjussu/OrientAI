"""V3b : fiches des concours communs (décision 14 de Matteo, option B, premier temps ; 18/11). ÉCRIT HORS BRANCHEMENT,
comme `ecoles_v3b.py`.

Deux sources seulement, déjà dans le lot :
- l'annexe 1 du document du ministère des places 2026 (« Banques et concours communs »), texte gelé dans
  `data/reference/v3b_annexe1.txt` (pages 1 et 2 de `places_concours_2026.pdf`, sha 0a542fe190aa) : le nom de chaque
  banque, et la phrase de renvoi pour les épreuves et les dates ;
- la table des places relue (`data/reference/v3b_places_2026.csv`).

Où vivent les fiches : dans la BASE, un nœud `concours:<clé>` par banque (type `etape`, nature `concours_commun`), ses noms de recherche en
`identifiant` (`alias_recherche_concours`). Pas dans le corpus de `chercher_connaissance` : ce corpus n'admet que des
extraits mot pour mot de pages officielles, ou des documents de Clairière sans chiffre public (`connaissance.py`, l. 58
à 61), et le changer change `corpus_sha` et oblige à recalculer l'index sémantique (appel d'embedding payant). C3 les
rend par `trouver_formation`, `lire_fiche` et le repli de `chercher_connaissance` sur un nom de banque ; aucune
description d'outil ne change (supposé 0 caractère au premier appel ; mesuré au banc « après »).

Règle de rattachement, écrite avant le calcul : une porte compte pour une banque si son libellé, une fois ôtés un niveau
(« 1 », « 2 », « (Bac+2) », « Bac+3 »…), un campus (« (campus X) ») et une précision après virgule, est EXACTEMENT un nom
de la banque (casse et accents ignorés). Une porte qui la nomme autrement est citée « non comptée », avec sa raison :
« Passerelle Bachelor » (le document ne dit pas que c'est le Concours Passerelle, décision de Jarvis du 18/11), un libellé
qui réunit plusieurs voies, « ECRICOME Littéraires » et « Concours Ecricome » (l'annexe 1 ne nomme qu'« Ecricome Prépa »). Un total écrit (rôle
`total`) n'est jamais une porte de la banque.
Levier (règle 9), `ORIENTIA_SABOTAGE_C=concours_compte_large` : toute porte qui nomme la banque compte ; le contrôle
T-V3B-CONCOURS doit rougir.
"""
from __future__ import annotations

import csv
import json
import os
import re
import unicodedata
from pathlib import Path

REF = Path(__file__).resolve().parents[2] / "data/reference"
# Clé -> (nom de l'annexe 1, noms exacts admis pour une porte, mot qui repère une porte qui la nomme).
BANQUES = {
    "bce": ("BCE", ["bce"], r"\bbce\b"),
    "ecricome_prepa": ("Ecricome Prépa", ["ecricome prepa"], r"ecricom"),
    "acces": ("ACCÈS", ["acces"], r"\bacces\b"),
    "egc": ("Banque d'épreuves EGC", ["concours egc", "banque d'epreuves egc"], r"\begc\b"),
    "passerelle": ("Concours Passerelle", ["passerelle", "concours passerelle"], r"passerelle"),
    "ecricome_bachelor": ("Ecricome Bachelor", ["ecricome bachelor"], r"ecricom"),
    "ecricome_tremplin": ("Ecricome Tremplin Bac+2 et Tremplin Bac+3", ["ecricome tremplin"], r"tremplin"),
    "sesame": ("Sésame", ["sesame", "concours sesame"], r"\bsesame\b"),
}
PHRASE_ANNEXE1 = ("Les candidats sont invités à se reporter aux communications des banques d'épreuves ou des écoles pour "
                  "les modalités d'inscription et pour les dates de concours.")


def plat(s: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()).strip()


def nom_nu(libelle: str) -> str:
    """Le libellé sans niveau, campus ni précision après virgule (« BCE (campus Clermont) » -> « bce »)."""
    t = plat(libelle).split(",")[0]
    t = re.sub(r"\(campus [^)]*\)|\(bac ?\+ ?\d\)|\bbac ?\+ ?\d\b|\(\s*\)", " ", t)
    t = re.sub(r"\s+[12]\s*$", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def annexe1() -> str:
    return (REF / "v3b_annexe1.txt").read_text(encoding="utf-8")


def construire(table: list[dict] | None = None, sabotage: str | None = None) -> list[dict]:
    """Une fiche par banque de l'annexe 1 : {cle, nom, ecoles: [{n, ecole_programme, places}], places, portes,
    non_comptees: [{n, libelle, nombre, raison}], phrase}."""
    sabotage = sabotage if sabotage is not None else os.environ.get("ORIENTIA_SABOTAGE_C")
    if table is None:
        with open(REF / "v3b_places_2026.csv", encoding="utf-8") as fh:
            table = list(csv.DictReader(fh, delimiter=";"))
    a1 = plat(annexe1())
    if plat(PHRASE_ANNEXE1) not in a1:
        raise ValueError("phrase de renvoi absente de l'annexe 1 gelée")
    fiches = []
    for cle, (nom, exacts, repere) in BANQUES.items():
        if not all(m in a1 for m in plat(nom).replace("'", " ").split() if len(m) > 2):
            raise ValueError(f"{nom} : nom absent de l'annexe 1 gelée (une liste tapée se contrôle contre sa source)")
        ecoles: dict[int, dict] = {}
        non = []
        for r in table:
            if not r["nombre"] or not re.search(repere, plat(r["porte_libelle"])):
                continue
            lib = plat(r["porte_libelle"])
            # Portes Ecricome : « Bachelor » et « Tremplin » vont à leur banque ; toute autre (« ECRICOME Littéraires »,
            # « Concours Ecricome ») est examinée par la fiche « Ecricome Prépa », où elle sera dite non comptée.
            if cle == "ecricome_bachelor" and "bachelor" not in lib or cle == "ecricome_tremplin" and "tremplin" not in lib:
                continue
            if cle == "ecricome_prepa" and ("bachelor" in lib or "tremplin" in lib):
                continue
            compte = sabotage == "concours_compte_large" or (
                nom_nu(r["porte_libelle"]) in exacts and r.get("role") != "total")
            if compte:
                e = ecoles.setdefault(int(r["n"]), {"n": int(r["n"]), "ecole_programme": r["ecole_programme"],
                                                    "places": 0})
                e["places"] += int(r["nombre"])
            else:
                raison = ("total écrit de la ligne, pas une porte de la banque" if r.get("role") == "total" else
                          "le document ne dit pas que c'est le " + nom if "bachelor" in plat(r["porte_libelle"])
                          and cle == "passerelle" else "libellé qui ne se réduit pas au nom de la banque")
                non.append({"n": int(r["n"]), "libelle": r["porte_libelle"], "nombre": int(r["nombre"]), "raison": raison})
        fiches.append({"cle": cle, "id": f"concours:{cle}", "nom": nom, "ecoles": sorted(ecoles.values(), key=lambda x: x["n"]),
                       "places": sum(e["places"] for e in ecoles.values()), "portes": len(ecoles),
                       "non_comptees": non, "phrase": PHRASE_ANNEXE1,
                       "source": "document du ministère des places 2026, annexe 1 et tableaux (février 2026)"})
    return fiches


# Noms de banque qui sont aussi des mots courants des intitulés : jamais un alias seuls, toujours précédés de
# « concours ». Mesure du 19/11 (base candidate 79210ffe1ff4) : « ACCÈS » nu rendait `concours:acces` à
# `trouver_formation("licence accès santé droit")`, et « accès » est un mot de 429 intitulés de la base (les LAS) ;
# les autres noms nus (Tremplin, Sésame, BCE) ne sont le mot d'aucun intitulé. Témoin :
# tests/test_pass_las.py::test_a5_las_droit_ne_rend_que_des_las, rouge sur 459f982c.
MOTS_COURANTS = {"acces"}


def alias(f: dict) -> list[str]:
    noms = {f["nom"], f["nom"].replace("Banque d'épreuves ", "concours ")}
    if not plat(f["nom"]).startswith("concours"):
        noms.add(f"concours {f['nom']}")
    if plat(f["nom"]) in MOTS_COURANTS:
        noms.discard(f["nom"])
    if f["cle"] == "ecricome_tremplin":
        noms |= {"Ecricome Tremplin", "Tremplin", "concours Tremplin"}
    if f["cle"] == "bce":
        noms |= {"Banque commune d'épreuves"} if "banque commune" in plat(annexe1()) else set()
    return sorted(noms)


def lignes_sqlite(fiches: list[dict]) -> tuple[list[dict], list[dict]]:
    """Nœuds et identifiants à écrire (base de travail, puis base_etape_c au branchement)."""
    # Type `etape` (schéma de `src/base_c/__init__.py` : `type_noeud` fermé, pas de « concours ») : le type des concours
    # de recrutement déjà en base (CAPES, CRPE, `{"nature": "concours"}`, mesure du 18/11 sur la base servie). Sans lien
    # ni `type_formation`, les lecteurs d'étapes du moteur ne les prennent pas (`metiers.py` l. 224, `etape_lue`).
    noeuds = [{"noeud_id": f["id"], "type_noeud": "etape", "libelle": f["nom"], "type_formation": None,
               "formation_id": None, "cree_par_regle": "V3B_CONCOURS",
               "attributs_json": json.dumps({"nature": "concours_commun",
                                             **{k: f[k] for k in ("nom", "ecoles", "places", "portes", "non_comptees",
                                                                  "phrase", "source")}}, ensure_ascii=False, sort_keys=True)}
              for f in fiches]
    ids = [{"noeud_id": f["id"], "systeme": "alias_recherche_concours", "valeur": a, "source_id": "mesr_places_concours_2026"}
           for f in fiches for a in alias(f)]
    return noeuds, ids
