"""Décision 4 B de Matteo (13521, 26/10, B137) : T-DERIVE rougit tant que la référence de dérive ne couvre pas tous les
faits ; le geste nommé qui la remet au vert est la réécriture de la référence. Ce script fait ce geste depuis une base
DÉJÀ construite, sans reconstruction (même fonction que `--ecrire-reference-derive` de `src.collect.base_etape_c`),
après avoir dit ce qu'il va écrire. Sans `--ecrire`, il n'écrit que dans `--sortie` (essai).

    PYTHONPATH=. python docs/domaines/eco_gestion/lot1/ecrire_reference_derive.py --base <base.sqlite> --sortie <csv>
    PYTHONPATH=. python docs/domaines/eco_gestion/lot1/ecrire_reference_derive.py --base <base.sqlite> --ecrire
"""
from __future__ import annotations

import argparse
import hashlib
import sqlite3
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(RACINE))
from src.collect import graphe_debouches as gd  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True, type=Path)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--sortie", type=Path, help="essai : la référence est écrite là, pas dans data/reference")
    g.add_argument("--ecrire", action="store_true", help="écrit data/reference/debouches/derive_reference.csv")
    a = ap.parse_args()
    cible = gd.REFERENCES / "derive_reference.csv" if a.ecrire else a.sortie
    sha = hashlib.sha256(a.base.read_bytes()).hexdigest()[:12]
    with sqlite3.connect(f"file:{a.base}?mode=ro", uri=True) as con:
        avant = gd.controle_derive(con, gd.References.charger())
        n = gd.ecrire_reference_derive(con, cible)
        refs = gd.References.charger()
        refs.derive = gd.lire_csv(cible)
        apres = gd.controle_derive(con, refs)
    print(f"base {sha} : {n} faits figés dans {cible}")
    print(f"T-DERIVE avant : {avant[:1]}")
    print(f"T-DERIVE après : {apres}")
    return 0 if not apres else 1


if __name__ == "__main__":
    sys.exit(main())
