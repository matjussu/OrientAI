"""Lot A : compte INDÉPENDANT des pages SCEI 2026, par les scripts du lot 7 (parse_scei.py, puis classe_scei.py, écrits le
08/10 dans ~/projets/_orientai-ref/sources-lot7-prepas-2026-10-08/scripts/, autre parseur que src/collect/prepas.py).
Lit le CSV classé et n'écrit que des comptes par filière (aucun libellé, aucune valeur de SCEI).
    python3 -I parse_scei.py data/raw/prepas/scei2026 scei2026.csv ; python3 -I classe_scei.py scei2026.csv classe.csv
    python3 -I compte_scei_independant.py classe.csv <sortie.json>"""
import csv, json, sys
from collections import defaultdict
R = list(csv.DictReader(open(sys.argv[1], encoding="utf-8")))
num = lambda x: int(x.replace("*", "").replace(" ", "").strip()) if (x or "").replace("*", "").replace(" ", "").strip().isdigit() else None  # noqa: E731
out = defaultdict(dict)
for f in sorted({r["filiere"] for r in R}):
    E = [r for r in R if r["filiere"] == f and r["type_ligne"] == "ecole"]
    I = sorted((num(r["integres"]) for r in E if num(r["integres"])), reverse=True)
    out[f] = {"lignes_ecole": len(E), "lignes_avec_integre": len(I), "integres": sum(I),
              "part_5_premieres": round(100 * sum(I[:5]) / sum(I), 1),
              "agregats": sum(1 for r in R if r["filiere"] == f and r["type_ligne"] == "agregat_concours"),
              "lignes_places_etoilees": sum(1 for r in E if r["asterisque_places"] == "1")}
json.dump(out, open(sys.argv[2], "w"), indent=1)
print(json.dumps(out))
