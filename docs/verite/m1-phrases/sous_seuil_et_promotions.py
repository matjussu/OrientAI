"""M1, suite du 03/12 : ce que la source publie sous le seuil, et les promotions cumulées.

1. CSV brut InserSup (`data/raw/insersup_diplomes_ensemble_2023_2024.csv` du dossier moteur, reflet de la prod) :
   pour les lignes « ensemble » de diplômés sans taux d'emploi à 12 mois, valeur de `nb_poursuivants_12` et motif
   `exception_12`.
2. Base servie : formations dont la ligne InserSup de rang 1 cumule deux promotions (`promotion` contient une virgule),
   avec et sans taux.

    .venv/bin/python docs/verite/m1-phrases/sous_seuil_et_promotions.py <csv> <base.sqlite> > sous_seuil_et_promotions.json
"""
import csv
import json
import sqlite3
import sys
from collections import Counter

csv_brut, base = sys.argv[1], sys.argv[2]
poursuivants, exceptions = Counter(), Counter()
for d in csv.DictReader(open(csv_brut, encoding="utf-8-sig"), delimiter=";"):
    if (d["genre"], d["nationalite"], d["regime_inscription"], d["obtention_diplome"]) != (
            "ensemble", "ensemble", "ensemble", "diplômé"):
        continue
    if d["tx_sortants_en_emploi_sal_fr_12"] not in ("", "nd"):
        continue
    p = d["nb_poursuivants_12"]
    poursuivants["nombre" if p.isdigit() else (p or "vide")] += 1
    s = d["nb_sortants_12"]
    exceptions[("0 sortant" if s == "0" else "1 à 19 sortants" if s.isdigit() else "sortants vide",
                d["exception_12"] or "(aucune)")] += 1

c = sqlite3.connect(base)
q = ("select count(distinct id) from insertion_lue where rang=1 and dispositif='InserSup' "
     "and promotion like '%,%' and taux_emploi_salarie_fr_12m is {} null")
print(json.dumps({
    "csv_lignes_sans_taux_poursuivants_12": dict(poursuivants),
    "csv_lignes_sans_taux_par_motif": {f"{a} | {b}": n for (a, b), n in exceptions.most_common()},
    "base_formations_promotions_cumulees": {
        "avec_taux": c.execute(q.format("not")).fetchone()[0],
        "sans_taux": c.execute(q.format("")).fetchone()[0],
    },
}, ensure_ascii=False, indent=1))
