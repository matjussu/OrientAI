"""Lot 4 : compare deux sorties de rendus_lot4.py (avant, après) et écrit un résumé et les rendus texte de l'outil.

    python3 -I comparer_rendus_lot4.py <avant.json> <apres.json> <base_apres.sqlite> <dossier_sortie>
"""
import json
import sqlite3
import sys
from pathlib import Path

avant, apres, base, sortie = sys.argv[1:5]
a, r = json.load(open(avant, encoding="utf-8")), json.load(open(apres, encoding="utf-8"))
ciel = {x[0] for x in sqlite3.connect(f"file:{base}?mode=ro", uri=True).execute(
    "SELECT id FROM formation WHERE filiere LIKE 'Cybersécurité, Informatique et réseaux, ELectronique - Option A%'")}
out = Path(sortie)
(out / "rendus").mkdir(parents=True, exist_ok=True)
lignes = ["# Lot 4 : rendus avant / après (généré par comparer_rendus_lot4.py)", "",
          f"avant : {avant} (code {a['code']})", f"après : {apres} (code {r['code']})", "", "## Outil metiers", ""]
for k in a["metiers"]:
    meme = a["metiers"][k] == r["metiers"][k]
    lignes.append(f"- {k} : {'identique à l octet' if meme else 'change'}")
    if not meme or k.startswith("lot4_"):
        (out / "rendus" / f"{k}.avant.txt").write_text(a["metiers"][k] + "\n", encoding="utf-8")
        (out / "rendus" / f"{k}.apres.txt").write_text(r["metiers"][k] + "\n", encoding="utf-8")
lignes += ["", "## Recherche filtrée par domaine (50 premiers identifiants rendus, plafond de l'outil)", ""]
for k in a["recherche"]:
    A, R = a["recherche"][k], r["recherche"][k]
    nouveaux = [i for i in R["ids"] if i not in A["ids"]]
    reste = {x: y for x, y in A.items() if x not in ("ids", "nb_resultats", "par_type")} == \
        {x: y for x, y in R.items() if x not in ("ids", "nb_resultats", "par_type")}
    lignes.append(f"- {k} : nb {A['nb_resultats']} -> {R['nb_resultats']} ; nouveaux parmi les 50 : {len(nouveaux)}, "
                  f"tous CIEL A : {all(i in ciel for i in nouveaux)} ; par type {A.get('par_type')} -> "
                  f"{R.get('par_type')} ; autres champs identiques : {reste}")
diff = [i for i in a["domaines"] if a["domaines"][i] != r["domaines"][i]]
lignes += ["", "## Bloc domaines de la route de lecture (toutes les formations)", "",
           f"- formations dont le bloc change : {len(diff)} ; toutes CIEL A : {set(diff) <= ciel} ; CIEL A : {len(ciel)}"]
(out / "COMPARAISON-rendus.md").write_text("\n".join(lignes) + "\n", encoding="utf-8")
print("\n".join(lignes))
