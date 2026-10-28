"""Usage : python docs/couverture/p2/mesures/b240_extraire_appels.py <sortie.json>, depuis la racine du dépôt.

Appels réels trouver_formation / chercher_formations avec commune(s), dans les traces archivées des bancs (octobre)."""
import json, sys, glob, re
vus = {}
def parcourir(x):
    if isinstance(x, dict):
        nom = x.get("nom") or x.get("name") or x.get("outil") or (x.get("function") or {}).get("name")
        args = x.get("arguments") if "arguments" in x else (x.get("function") or {}).get("arguments")
        if nom in ("trouver_formation", "chercher_formations") and args is not None:
            if isinstance(args, str):
                try: args = json.loads(args)
                except Exception: args = None
            if isinstance(args, dict) and (args.get("commune") or args.get("communes")):
                vus[(nom, json.dumps(args, ensure_ascii=False, sort_keys=True))] = 1
        for v in x.values(): parcourir(v)
    elif isinstance(x, list):
        for v in x: parcourir(v)
for f in sorted(glob.glob("results/multiversion/2026-10-*/*.jsonl")) + sorted(glob.glob("results/multiversion/2026-10-*/reponses_*.json")):
    if "chatgpt" in f: continue
    txt = open(f, encoding="utf-8").read()
    try:
        objs = [json.loads(l) for l in txt.splitlines() if l.strip()] if f.endswith(".jsonl") else [json.loads(txt)]
    except Exception:
        continue
    parcourir(objs)
out = [{"outil": k[0], "arguments": json.loads(k[1])} for k in vus]
json.dump(out, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
from collections import Counter
print(len(out), Counter(o["outil"] for o in out))
