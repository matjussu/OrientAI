"""Relève tous les appels archivés (results/**) de chercher_formations, trouver_formation, lister_valeurs : arguments
distincts par outil, et le nombre d'occurrences. Même marche que effet_b2.py (b16_b17/mesures)."""
import glob, json, sys
OUTILS = ("chercher_formations", "trouver_formation", "lister_valeurs")
vus = {o: {} for o in OUTILS}
def marcher(x):
    if isinstance(x, dict):
        if x.get("nom") in OUTILS and "arguments" in x:
            a = x["arguments"]
            try:
                a = json.loads(a) if isinstance(a, str) else a
            except json.JSONDecodeError:
                a = None
            if isinstance(a, dict):
                k = json.dumps(a, ensure_ascii=False, sort_keys=True)
                e = vus[x["nom"]].setdefault(k, {"arguments": a, "occurrences": 0})
                e["occurrences"] += 1
        for v in x.values(): marcher(v)
    elif isinstance(x, list):
        for v in x: marcher(v)
fichiers = 0
for f in sorted(glob.glob("results/**/*.json*", recursive=True)):
    if not f.endswith((".json", ".jsonl")): continue
    txt = open(f, errors="ignore").read()
    if not any(o in txt for o in OUTILS): continue
    try:
        objs = [json.loads(l) for l in txt.splitlines() if l.strip()] if f.endswith(".jsonl") else [json.loads(txt)]
    except (json.JSONDecodeError, UnicodeDecodeError):
        continue
    fichiers += 1
    for o in objs: marcher(o)
json.dump({o: list(v.values()) for o, v in vus.items()}, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print(fichiers, "fichiers ;", {o: (len(v), sum(e["occurrences"] for e in v.values())) for o, v in vus.items()})
