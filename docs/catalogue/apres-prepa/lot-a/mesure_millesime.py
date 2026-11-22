"""Lot A (ordre 2026-11-21-1235) : SCEI 2025 contre SCEI 2026, les 9 pages de 2e année, avec la règle d'extraction de
main (src/collect/prepas.py, `scei`, recopiée ici sur un texte en mémoire). Les pages 2026 sont lues en mémoire et rien
n'en est enregistré (autorisation de SCEI : écrit non lu) ; la sortie ne porte que des comptes.

    python3 -I mesure_millesime.py <racine_code> <dossier_scei2025> <sortie.json>
"""
import json, sys, time, urllib.request, hashlib
from collections import Counter, defaultdict

racine, d25, sortie = sys.argv[1:4]
sys.path.insert(0, racine)
from src.collect import prepas as cp  # noqa: E402


def extraire(texte):
    p = cp._Table()
    p.feed(texte)
    brutes = [(b, r, a) for b, r, a in p.lignes if "data-eco_cod" in a and len(r) >= 17]
    n_con = Counter(a.get("data-con_cod") for _, _, a in brutes)
    banques, agregats = defaultdict(list), 0
    for b, r, a in brutes:
        if r[0].startswith("Concours") and n_con[a.get("data-con_cod")] >= 3:
            agregats += 1
        else:
            banques[b].append((r[0], cp._entier(r[10]), cp._entier(r[16])))
    return banques, agregats


out = {"lu_le": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "filieres": {}}
for fil in ("MP", "MPI", "PSI", "PC", "PT", "TSI", "BCPST", "TB", "TPC"):
    t25 = open(f"{d25}/{fil.lower()}.html", encoding="utf-8", errors="replace").read()
    req = urllib.request.Request(f"https://www.scei-concours.fr/stat2026/{fil.lower()}.html",
                                 headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        t26 = r.read().decode("utf-8", errors="replace")
    res = {}
    for an, t in (("2025", t25), ("2026", t26)):
        b, ag = extraire(t)
        lignes = [x for v in b.values() for x in v]
        res[an] = {"banques": len(b), "lignes_ecole": len(lignes), "agregats": ag,
                   "integres": sum(x[1] or 0 for x in lignes), "places": sum(x[2] or 0 for x in lignes),
                   "_lib": {(bq, x[0]) for bq, v in b.items() for x in v}, "_bq": set(b)}
    l25, l26 = res["2025"].pop("_lib"), res["2026"].pop("_lib")
    b25, b26 = res["2025"].pop("_bq"), res["2026"].pop("_bq")
    out["filieres"][fil] = {**res, "sha12_2026_lu": hashlib.sha256(t26.encode()).hexdigest()[:12],
                            "lignes_communes": len(l25 & l26), "seulement_2025": len(l25 - l26),
                            "seulement_2026": len(l26 - l25), "banques_communes": len(b25 & b26),
                            "banques_seulement_2025": sorted(b25 - b26), "banques_seulement_2026": sorted(b26 - b25)}
json.dump(out, open(sortie, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for k, v in out["filieres"].items():
    print(k, v["2025"], v["2026"], "communes", v["lignes_communes"], "-25", v["seulement_2025"], "+26", v["seulement_2026"],
          "banques -", v["banques_seulement_2025"], "+", v["banques_seulement_2026"])
