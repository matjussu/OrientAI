"""Liste attendue des fiches neuves d'écoles en éco-gestion (T-ECO-PERIMETRE, arbitrage de Jarvis du 18/11 après le refus
de la base) : `data/reference/domaines/v3b_eco_perimetre.csv`, tirée des tables gelées, jamais tapée (règle 13, iii).

Elle ne lit pas la construction : identifiant = sha1(AF|UAI|RNCP|porte) de chaque ligne `aucune_fiche` ou
`entree_en_cours_d_etudes` de v3b_actions.json ; domaine = éco-gestion si la famille Onisep est « école de commerce »,
sinon le domaine unique des fiches Parcoursup du même UAI dans la BASE SERVIE (train 1, 0cf2d76283bc, lecture immuable),
sinon celui de v3b_domaines_neuves.csv. Usage : python docs/catalogue/v3b/tables/perimetre_eco.py <base servie>"""
import csv
import hashlib
import json
import sqlite3
import sys
from collections import Counter
from pathlib import Path

RACINE = Path(__file__).resolve().parents[4]
REF = RACINE / "data/reference"
NEUVES = {"aucune_fiche", "entree_en_cours_d_etudes"}

base = sqlite3.connect(f"file:{sys.argv[1]}?immutable=1", uri=True)
par_uai: dict[str, Counter] = {}
for uai, dom in base.execute("SELECT uai, domaine FROM formation WHERE espace = 'psup' AND uai IS NOT NULL"):
    par_uai.setdefault(uai, Counter())[dom] += 1
with open(REF / "v3b_domaines_neuves.csv", encoding="utf-8") as f:
    table = {r["cle"]: r["domaine"] for r in csv.DictReader(f, delimiter=";")}
lignes = []
for a in json.loads((REF / "v3b_actions.json").read_text(encoding="utf-8"))["lignes"]:
    if a["rattachement"] not in NEUVES:
        continue
    id_ = "univ:e" + hashlib.sha1(f"{a['AF']}|{a['uai']}|{a['rncp']}|{a['porte']}".encode()).hexdigest()[:10]
    doms = par_uai.get(a["uai"], Counter())
    dom = ("eco_gestion" if a["famille_onisep"] == "école de commerce" else
           next(iter(doms)) if len(doms) == 1 else table.get(f"{a['AF']}|{a['uai']}", "non_precise"))
    if dom == "eco_gestion":
        lignes.append({"id": id_, "domaine": dom, "cle": a["cle"]})
lignes.sort(key=lambda x: x["id"])
with open(REF / "domaines/v3b_eco_perimetre.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["id", "domaine", "cle"], delimiter=";", lineterminator="\n")
    w.writeheader()
    w.writerows(lignes)
print(len(lignes), "fiches neuves d'écoles en éco-gestion")
