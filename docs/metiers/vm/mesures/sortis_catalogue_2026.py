"""Liens métiers lus perdus par une base construite sur le catalogue 2026, et pourquoi.

Lecture seule. Usage (depuis la racine du dépôt) :
    PYTHONPATH=. python docs/metiers/vm/mesures/sortis_catalogue_2026.py <base sans catalogue> <base catalogue 2026> \
        <dossier du catalogue (ORIENTIA_CATALOGUE_DIR)>
Pour chaque lien de `metier_lu` présent dans la première base et absent de la seconde : le nœud diplôme existe-t-il
encore, et chacune des formations qui le portaient (liens vers lui dans la première base) est-elle dans `ids_sortis` du
catalogue 2026. Mesure du 17/11 : base_vm5 (2 103) contre la base du train 1 989775fc3c26 (2 098), 5 liens, 3 diplômes
sans nœud, 7 formations toutes sorties ; aucun lien neuf. Origine : ordre de Jarvis du 17/11 (comptes de test_metiers).
"""
from __future__ import annotations

import os
import sqlite3
import sys


def main(avant: str, apres: str, dossier: str) -> None:
    os.environ["ORIENTIA_CATALOGUE"] = "2026"
    os.environ["ORIENTIA_CATALOGUE_DIR"] = dossier
    from src.collect.session_catalogue import fiches_du_catalogue
    sorties = fiches_du_catalogue()["sorties"]
    a, b = (sqlite3.connect(f"file:{p}?mode=ro", uri=True) for p in (avant, apres))
    q = "SELECT de, metier FROM metier_lu"
    la, lb = set(a.execute(q)), set(b.execute(q))
    print({"avant": len(la), "apres": len(lb), "perdus": len(la - lb), "neufs": len(lb - la)})
    for de, met in sorted(la - lb):
        noeud = b.execute("SELECT 1 FROM noeud WHERE noeud_id = ?", (de,)).fetchone() is not None
        forms = sorted({r[0] for r in a.execute("SELECT de FROM lien WHERE vers = ? AND de NOT LIKE 'met:%'", (de,))})
        print(f"{de} -> {met} | noeud dans la base 2026 : {noeud} | formations : "
              + ", ".join(f"{f} ({'sortie' if f in sorties else 'PAS SORTIE'})" for f in forms))
    for x in sorted(lb - la):
        print("NEUF", x)


if __name__ == "__main__":
    main(*sys.argv[1:4])
