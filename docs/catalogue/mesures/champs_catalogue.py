"""Vague 1 : ce que le catalogue N donne à la chaîne, comparé aux jeux de session 2025 (lecture seule, hors ligne).

Usage : champs_catalogue.py <catalogue_N.csv> [parcoursup_2025.csv] [parcoursup_apprentissage_2025.csv]
Mesure les trois cas (présente en 2025, neuve, sortie) et, pour les neuves, si `code_formation`, `nmc` ou `rnd`
déterminent de façon univoque (fili, form_lib_voe_acc, fil_lib_voe_acc), lus sur les formations présentes aux deux.
"""
from __future__ import annotations

import csv
import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
GROUPE = ("fili", "form_lib_voe_acc", "fil_lib_voe_acc")


def lire(p: Path, cle: str) -> dict[str, dict]:
    return {r[cle]: r for r in csv.DictReader(open(p, encoding="utf-8-sig"), delimiter=";")}


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()[:12]


def main(cat_p: Path, psup_p: Path, app_p: Path) -> dict:
    cat, psup, app = lire(cat_p, "gta"), lire(psup_p, "cod_aff_form"), lire(app_p, "cod_aff_form")
    session = {**psup, **app}
    communes = set(session) & set(cat)
    neuves = [g for g in cat if g not in session]
    res = {
        "entrees": {"catalogue": {"chemin": str(cat_p), "sha256": sha(cat_p)},
                    "psup_2025": sha(psup_p), "app_2025": sha(app_p)},
        "catalogue": len(cat),
        "presentes_en_2025": {"psup": len(set(psup) & set(cat)), "app": len(set(app) & set(cat))},
        "neuves": len(neuves),
        "sorties": {"psup": len(set(psup) - set(cat)), "app": len(set(app) - set(cat))},
        "neuves_en_apprentissage": sum(bool(cat[g]["app"]) for g in neuves),
        "cles": {},
    }
    for cle in ("code_formation", "nmc", "rnd"):
        m = defaultdict(set)
        for g in communes:
            m[cat[g][cle]].add(tuple(session[g][c] for c in GROUPE))
        connues = [g for g in neuves if cat[g][cle] in m]
        univoques = [g for g in connues if len(m[cat[g][cle]]) == 1]
        res["cles"][cle] = {
            "valeurs": len(m), "univoques": sum(len(v) == 1 for v in m.values()),
            "neuves_cle_connue": len(connues), "neuves_cle_univoque": len(univoques),
            "neuves_cle_inconnue_par_type": Counter(cat[g]["tf"] for g in neuves if g not in set(connues)).most_common(12),
        }
    return res


if __name__ == "__main__":
    cat_p = Path(sys.argv[1]).resolve()
    psup_p = Path(sys.argv[2] if len(sys.argv) > 2 else RACINE / "data/raw/parcoursup_2025.csv").resolve()
    app_p = Path(sys.argv[3] if len(sys.argv) > 3 else RACINE / "data/raw/parcoursup_apprentissage_2025.csv").resolve()
    r = main(cat_p, psup_p, app_p)
    (ICI / "champs_catalogue.json").write_text(json.dumps(r, ensure_ascii=False, indent=1))
    print(json.dumps({k: v for k, v in r.items() if k != "entrees"}, ensure_ascii=False, indent=1))
