"""Comptes des sources entières, pour dire si une liste rendue par l'outil `metiers` est limitée (ordre
2026-10-07-1423, points 5 et 5bis ; accord de Jarvis du 07/10, Matteo 11726).

La base `c44cb994d85e` ne relie que le fil des maths : elle ne porte ni le nombre de formations minimales que cite la
fiche Onisep d'un métier (mesure du 07/10 : MET.861 n'a que ses 2 formations jointes dans `metier_lu` et `lien`, aucun
compte dans le noeud), ni le nombre de licences que l'arrêté juge compatibles avec un master (215 masters dans la base,
214 dont l'annexe cite plus de licences que la base n'en relie, avant alias). Ce script lit ces comptes dans les MÊMES
sources vérifiées que la construction de la base, et les écrit dans `src/v2/metiers_fiches.json`, lu par l'outil :
- fiches Onisep : `chemin_verifie("onisep_ideo_fiches_metiers")` (empreinte contre le verrou
  `data/reference/sources_officielles.json`), nombre d'identifiants FOR distincts de `formations_min_requise`, par
  métier (`MET.n`) ;
- annexe de l'arrêté du 29/06/2026 : `ReferencesFil.charger()` (empreintes contre `releves.json`), paires du texte
  alias appliqués (`paires_texte`, la référence de T-FIL-TEXTE), nombre de licences distinctes par master.

Le fichier porte sa provenance (chemins, sha256, version du script) et aucune date de génération : il se régénère à
l'identique tant que les sources ne changent pas (`tests/test_metiers_fiches.py` le vérifie). Il se renouvelle
avec la base (backlog : même chantier que le renouvellement annuel de l'annexe).

    PYTHONPATH=. python -m src.collect.metiers_fiches            # écrit src/v2/metiers_fiches.json
    PYTHONPATH=. python -m src.collect.metiers_fiches --verifier # code 1 si le fichier ne correspond plus aux sources
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import xml.etree.ElementTree as ET
import zipfile
from collections import defaultdict
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
SORTIE = RACINE / "src/v2/metiers_fiches.json"
VERSION = 1
SOURCE_FICHES = "onisep_ideo_fiches_metiers"


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def construire() -> dict:
    from src.collect.graphe_fil_maths import PAIRES, REFERENCES, ReferencesFil
    from src.collect.ideo_fiches import normalize_all_metiers
    from src.collect.sources_officielles import charger_verrou, chemin_verifie

    zp = chemin_verifie(SOURCE_FICHES)
    with zipfile.ZipFile(zp) as z:
        (nom,) = [n for n in z.namelist() if n.endswith(".xml")]
        with z.open(nom) as fh:
            fiches = normalize_all_metiers(ET.parse(fh).getroot().findall("metier"))
    formations = {}
    for x in fiches:
        ids = {f["id"] for f in x["formations_min_requise"] if f.get("id")}
        formations[x["identifiant"]] = len(ids)

    ref = ReferencesFil.charger()
    licences: dict[str, set[str]] = defaultdict(set)
    for lic, master in ref.paires_texte():
        licences[master].add(lic)

    verrou = charger_verrou()[SOURCE_FICHES]
    alias = REFERENCES / "alias_mention_master.csv"
    return {
        "provenance": {
            "script": "src/collect/metiers_fiches.py", "version": VERSION,
            "fiches_onisep": {"source_id": SOURCE_FICHES, "chemin": verrou["chemin"], "sha256": verrou["sha256"],
                              "producteur": verrou["producteur"], "telecharge_le": verrou["telecharge_le"],
                              "champ": "formations_min_requise (identifiants FOR distincts)"},
            "annexe_compat": {"chemin": str(PAIRES.relative_to(RACINE)), "sha256": _sha(PAIRES),
                              "alias": str(alias.relative_to(RACINE)), "alias_sha256": _sha(alias),
                              "lecture": "ReferencesFil.paires_texte (alias appliqués)"},
        },
        "formations_min_requise": dict(sorted(formations.items())),
        "licences_compatibles": {m: len(ls) for m, ls in sorted(licences.items())},
    }


def ecrire(d: dict, p: Path = SORTIE) -> None:
    p.write_text(json.dumps(d, ensure_ascii=False, indent=1, sort_keys=False) + "\n", encoding="utf-8")


def ecarts(fichier: dict, sources: dict) -> list[str]:
    """Différences entre le fichier versionné et les sources relues (vide : à jour)."""
    out = []
    if fichier.get("provenance") != sources["provenance"]:
        out.append("provenance différente")
    for cle in ("formations_min_requise", "licences_compatibles"):
        a, b = fichier.get(cle) or {}, sources[cle]
        out += [f"{cle}[{k}] : {a.get(k)} dans le fichier, {b.get(k)} dans la source"
                for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k)]
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--verifier", action="store_true")
    a = ap.parse_args()
    d = construire()
    if a.verifier:
        e = ecarts(json.loads(SORTIE.read_text(encoding="utf-8")), d)
        print("\n".join(e) or "à jour")
        sys.exit(1 if e else 0)
    ecrire(d)
    print(f"{SORTIE.relative_to(RACINE)} : {len(d['formations_min_requise'])} métiers, "
          f"{len(d['licences_compatibles'])} masters")
