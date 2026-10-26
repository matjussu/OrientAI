"""T-ECO-ANCIENNES (lot 1 éco-gestion, ordre 2026-10-22-1450) : les sorties lues par l'élève sur les fiches de la base
d'avant (informatique, maths, santé : les 3 945 fiches de 8f1827b322de) sont identiques à l'octet, sauf des changements
énumérés et expliqués. Méthode de docs/debouches/socle/preuve_socle.py (27 711 sorties), adaptée :
- les fiches et les paires sont celles de la base d'avant (`data/reference/domaines/eco_domaines_avant.csv`), sur les
  deux bases, pour que les clés se répondent ;
- les outils sont activés comme dans la version servie : `--version v2l` (code de main) ou `v2n` (code du lot, avec le
  périmètre calculé) ;
- les sorties sont écrites compressées (gzip), une ligne JSON par sortie {"k", "h", "v"}.

Lecture seule, 0 appel modèle. À lancer sous `unshare -rn`, un déversement à la fois.

    python -I anciennes.py dump --racine <arbre> --base <sqlite> --version v2l|v2n --sortie <f.jsonl.gz>
    python -I anciennes.py comparer <avant.jsonl.gz> <apres.jsonl.gz> --sortie <ecarts.json>
"""
from __future__ import annotations

import argparse
import csv
import dataclasses
import gzip
import hashlib
import json
import os
import sys
import time
from pathlib import Path

ICI = Path(__file__).resolve().parent
IDS_AVANT = ICI.parents[4] / "data/reference/domaines/eco_domaines_avant.csv"
RECHERCHES = [  # celles de preuve_socle.py, plus deux qui touchent le domaine voisin
    ("chercher_formations", {"types": ["pass"], "limite": 50}),
    ("chercher_formations", {"types": ["las"], "limite": 50, "tri": {"champ": "taux_acces", "sens": "asc"}}),
    ("chercher_formations", {"types": ["las"], "regions": ["Île-de-France"], "limite": 50}),
    ("chercher_formations", {"types": ["bts"], "limite": 50}),
    ("chercher_formations", {"types": ["but"], "limite": 50}),
    ("chercher_formations", {"types": ["licence"], "limite": 50}),
    ("chercher_formations", {"types": ["ecole_ingenieur"], "limite": 50}),
    ("chercher_formations", {"types": ["bts"], "apprentissage": True, "limite": 50}),
    ("chercher_formations", {"intitule_contient": "informatique", "limite": 50, "tri": {"champ": "places", "sens": "desc"}}),
    ("chercher_formations", {"types": ["licence"], "taux_acces_min": 50, "limite": 50}),
    ("chercher_masters", {"limite": 50}),
    ("chercher_masters", {"mention_contient": "informatique", "limite": 50}),
    ("chercher_formations", {"domaines": ["info"], "limite": 50}),
    ("chercher_formations", {"domaines": ["maths"], "types": ["licence"], "limite": 50}),
    ("chercher_formations", {"domaines": ["sante"], "types": ["las"], "limite": 50}),
    ("chercher_formations", {"intitule_contient": "zzz introuvable"}),
]


def _json(obj) -> str:
    if dataclasses.is_dataclass(obj):
        obj = dataclasses.asdict(obj)
    return json.dumps(obj, ensure_ascii=False, default=repr)


def dump(racine: Path, base: Path, version: str, sortie: Path) -> int:
    with IDS_AVANT.open(encoding="utf-8") as fh:
        ids = [x["id"] for x in csv.DictReader(fh, delimiter=";")]
    if not ids:
        raise SystemExit("liste des fiches d'avant vide : la comparaison porterait sur zéro fiche")
    sys.path.insert(0, str(racine))
    os.chdir(racine)
    from src.api import fiches, forme
    from src.v2 import outils as mod
    from src.v2.outils import Outils
    if not mod.__file__.startswith(str(racine)):
        raise SystemExit(f"code lu ailleurs que dans la racine : {mod.__file__}")
    o = Outils(base, conversation=True, fil=True)
    o.activer_metiers(v06=True)
    o.activer_lot_v2()
    if version == "v2n":
        o.activer_perimetre()
    con = o.base.con
    n, t0 = 0, time.time()
    with gzip.open(sortie, "wt", encoding="utf-8") as fh:
        def ecrire(cle: str, obj) -> None:
            nonlocal n
            v = _json(obj)
            fh.write(json.dumps({"k": cle, "h": hashlib.sha256(v.encode()).hexdigest(), "v": v}, ensure_ascii=False) + "\n")
            n += 1

        for k, i in enumerate(ids):
            ess = o.executer("lire_fiche", {"id": i})
            det = o.executer("lire_fiche", {"id": i, "detail": True})
            ecrire(f"v2_lire_fiche|{i}|essentiel", ess)
            ecrire(f"v2_lire_fiche|{i}|detail", det)
            ecrire(f"metiers|{i}", o.executer("metiers", {"id": i}))
            ecrire(f"trame|{i}", forme.formations({"designees": [i], "valeurs_designees": det.valeurs}, con))
            if k + 1 < len(ids):
                j = ids[k + 1]
                ecrire(f"comparer|{i}|{j}", o.executer("comparer", {"ids": [i, j]}))
        for lot in range(0, len(ids), 50):
            ecrire(f"fiches|{lot:05d}", fiches.lire(con, ids[lot:lot + 50]))
        for k, (nom, args) in enumerate(RECHERCHES):
            ecrire(f"chercher|{k:02d}|{nom}", o.executer(nom, args))
    print(f"{sortie} : {n} sorties, {len(ids)} fiches, {time.time() - t0:.0f} s")
    return 0


def comparer(avant: Path, apres: Path, sortie: Path) -> int:
    def lire(p: Path) -> dict:
        with gzip.open(p, "rt", encoding="utf-8") as fh:
            return {d["k"]: d for d in map(json.loads, fh)}
    a, b = lire(avant), lire(apres)
    communes = sorted(set(a) & set(b))
    ecarts = [k for k in communes if a[k]["h"] != b[k]["h"]]
    par_type: dict[str, int] = {}
    for k in ecarts:
        par_type[k.split("|")[0]] = par_type.get(k.split("|")[0], 0) + 1
    doc = {"avant": str(avant), "apres": str(apres), "sorties_comparees": len(communes),
           "identiques": len(communes) - len(ecarts), "ecarts": len(ecarts), "ecarts_par_sortie": par_type,
           "cles_seulement_avant": sorted(set(a) - set(b)), "cles_seulement_apres": sorted(set(b) - set(a)),
           "detail": {k: {"avant": a[k]["v"], "apres": b[k]["v"]} for k in ecarts}}
    sortie.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: doc[k] for k in ("sorties_comparees", "identiques", "ecarts", "ecarts_par_sortie")},
                     ensure_ascii=False))
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sous = ap.add_subparsers(dest="cmd", required=True)
    d = sous.add_parser("dump")
    d.add_argument("--racine", type=Path, required=True)
    d.add_argument("--base", type=Path, required=True)
    d.add_argument("--version", choices=("v2l", "v2n"), required=True)
    d.add_argument("--sortie", type=Path, required=True)
    c = sous.add_parser("comparer")
    c.add_argument("avant", type=Path)
    c.add_argument("apres", type=Path)
    c.add_argument("--sortie", type=Path, required=True)
    a = ap.parse_args()
    sys.exit(dump(a.racine, a.base, a.version, a.sortie) if a.cmd == "dump" else comparer(a.avant, a.apres, a.sortie))
