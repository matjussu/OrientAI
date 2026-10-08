"""Relecture simulée de la table du lot 4 (correspondance_for_lot4.csv) sur une COPIE de la base : mesure de l'état
relu, jamais une décision. Elle rend `valide` les liens fiche -> option ou parcours, et les liens option ou parcours ->
métier que cette relecture débloque : ceux que Matteo a validés (11821, liens_metiers_decides.csv) et les liens ajoutés
valides (liens_metiers_ajoutes.csv). Les rejets restent rejetés.

    python3 -I simuler_relecture_lot4.py <base> <copie>
"""
import csv
import shutil
import sqlite3
import sys
from pathlib import Path

REF = Path(__file__).resolve().parents[4] / "data/reference/metiers"
base, copie = sys.argv[1:3]


def lire(nom: str) -> list[dict]:
    with (REF / nom).open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh, delimiter=";"))


noeuds = {x["noeud"] for x in lire("correspondance_for_lot4.csv")}
valides = {(x["mention_noeud"], x["metier"]) for x in lire("liens_metiers_decides.csv")
           if x["statut"] == "valide" and x["mention_noeud"] in noeuds}
valides |= {(x["de"], x["vers"]) for x in lire("liens_metiers_ajoutes.csv") if x["statut"] == "valide"}
shutil.copyfile(base, copie)
con = sqlite3.connect(copie)
n = con.execute("UPDATE lien SET statut = 'valide', relu_par = 'simulation', relu_le = '2026-10-08' WHERE statut = "
                "'propose' AND regle_id = 'correspondance_for_lot4_2026'").rowcount
m = 0
for de, vers in sorted(valides):
    m += con.execute("UPDATE lien SET statut = 'valide', relu_par = 'simulation', relu_le = '2026-10-08' WHERE de = ? "
                     "AND vers = ? AND nature = 'accessible_avec' AND statut = 'propose'", (de, vers)).rowcount
con.commit()
print(f"{n} liens fiche -> option ou parcours, {m} liens vers un métier (sur {len(valides)} validés) : propose -> valide")
if not n or m != len(valides):
    sys.exit("simulation incomplète : la mesure « relue » ne serait pas l'état relu")
