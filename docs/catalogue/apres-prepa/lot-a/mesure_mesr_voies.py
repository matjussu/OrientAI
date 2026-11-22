"""Lot A : pour chaque fiche de prépa du périmètre (PCSI, PTSI, TSI, BCPST, TB, TPC, ECG, ECT), la 2e année de sa
voie existe-t-elle dans le même lycée (MESR 2025-2026, jointure par UAI comme `lycees_mesr` de main) ?
    python3 -I mesure_mesr_voies.py <mesr.csv> <base.sqlite> <sortie.json>"""
import csv, json, sqlite3, sys
from collections import defaultdict, Counter

mesr, base, sortie = sys.argv[1:4]
# 2e années d'une voie : arrêté de 1995 l. 59 et 61 (PCSI, PTSI) ; même nom pour TSI, TPC (art. 11), BCPST (art. 12) ;
# TB : page du ministère l. 51 ; ECG, ECT : spécialité MESR de 2e année de la voie (aucun arrêté dans le corpus)
DEUX = {"PCSI": ("PC", "PSI"), "PTSI": ("PT", "PSI"), "TSI": ("TSI",), "TPC": ("TPC",), "BCPST": ("BCPST",), "TB": ("TB",),
        "ECG": ("CL. PREPAR. ECON.&COMMERC.GENER.",), "ECT": ("CL. PREPAR. ECON.&COMMERC.TECHN.",)}
par_uai = defaultdict(set)
for x in csv.DictReader(open(mesr, encoding="utf-8-sig"), delimiter=";"):
    if x["degre_d_etudes"] == "2":
        par_uai[x["uai"]].add(x["specialite"].split(" (")[0].strip().replace(" *", "*").rstrip("*"))
con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
out = {}
for fid, fil, uai in con.execute("select id, filiere, uai from formation where type='cpge'"):
    voie = "ECG" if fil.startswith("ECG") else "ECT" if fil.startswith("ECT") else fil
    if voie not in DEUX:
        continue
    c = out.setdefault(voie, Counter())
    c["fiches"] += 1
    c["uai_dans_mesr"] += uai in par_uai
    c["deuxieme_sur_place"] += bool(par_uai.get(uai, set()) & set(DEUX[voie]))
json.dump({k: dict(v) for k, v in out.items()}, open(sortie, "w"), indent=1)
for k, v in out.items():
    print(k, dict(v))
