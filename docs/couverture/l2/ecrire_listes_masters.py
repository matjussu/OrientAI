"""Listes de contrôle du lot L2 (ordre 2026-10-27-1310), écrites par script : `data/reference/domaines/mm_perimetre.csv`,
chaque parcours MonMaster 2025 qui entre, avec son domaine attendu (secteur nommé de la table d'inclusion, sinon clé
d'affichage de son secteur SISE, sinon de sa discipline) ; les parcours exclus (AEI, 13369) n'y sont pas. Limite assumée,
comme pour les BTS : la liste suit la même règle que la construction ; elle prouve que chaque fiche arrive avec ce
domaine, la relecture de Matteo tranche les rangements. Sans changement de domaine décidé : `mm_changements_domaine.csv`
vide ; la base d'avant est celle du lot L1 (`base_avant_l2.csv`).

    PYTHONPATH=. python docs/couverture/l2/ecrire_listes_masters.py <base_avant.sqlite>
"""
import csv
import json
import sqlite3
import sys
from pathlib import Path

from src.collect.inclusion import Inclusion

RACINE = Path(__file__).resolve().parents[3]
DOM = RACINE / "data/reference/domaines"


def ecrire(nom, colonnes, lignes):
    with (DOM / nom).open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=colonnes, delimiter=";", lineterminator="\n")
        w.writeheader()
        w.writerows(lignes)


def main(base_avant: str) -> int:
    inc = Inclusion.charger()
    vers_affichage = inc.affichage()                      # domaine d'une ligne nommée -> clé d'affichage
    aff = {(r["niveau"], r["code"]): (r["affichage"], r["statut"]) for r in csv.DictReader(
        (DOM / "affiche_comme.csv").open(encoding="utf-8"), delimiter=";") if r["nomenclature"] == "sise"}
    lignes = []
    for m in json.loads((RACINE / "data/raw/monmaster_2025.json").read_text(encoding="utf-8")):
        dom = inc.domaine_master(m.get("secteur_disci_lib"), m.get("mention"))
        if dom is None or inc.master_exclu(m.get("secteur_disci_lib"), m.get("mention")):
            continue
        a = aff.get(("sect", m["secteur_disci"])) or aff.get(("disc", m["discipline"]))
        if (m.get("secteur_disci_lib"), m.get("mention")) in inc.mentions_incluses:
            a = (dom, "valide")                           # relectures 13645 : ligne de mention de inclusion.csv, relue
        if dom == "sise":
            if a is None:
                continue
            dom = a[0]
        lignes.append({"id": f"mm:{m['ifc']}", "domaine": dom, "affichage": vers_affichage.get(dom, dom),
                       "secteur": m["secteur_disci_lib"], "statut_affichage": a[1] if a else ""})
    if not lignes:
        raise ValueError("liste vide : la preuve porterait sur zéro fiche")
    lignes.sort(key=lambda x: x["id"])
    ecrire("mm_perimetre.csv", ["id", "domaine", "affichage", "secteur", "statut_affichage"], lignes)
    con = sqlite3.connect(f"file:{base_avant}?mode=ro&immutable=1", uri=True)
    ecrire("base_avant_l2.csv", ["id", "domaine"],
           [{"id": i, "domaine": d} for i, d in con.execute("SELECT id, domaine FROM formation ORDER BY id")])
    ecrire("mm_changements_domaine.csv", ["id", "avant", "apres", "decision"], [])
    print(json.dumps({"mm_perimetre": len(lignes)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
