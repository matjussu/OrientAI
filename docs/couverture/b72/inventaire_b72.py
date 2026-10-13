"""B72, portée : inventaire des appels de recherche archivés (chercher_formations avec intitule_contient,
trouver_formation), dédoublonnés par (outil, arguments). Lecture seule.
usage : python3 -I inventaire_b72.py <racine_depot> <sortie.json>"""
import json
import sys
from pathlib import Path

racine, sortie = Path(sys.argv[1]), Path(sys.argv[2])
vus, fichiers, tours = {}, 0, 0
for p in sorted(racine.glob("results/**/*.jsonl")):
    lu = False
    try:
        lignes = p.read_text(encoding="utf-8").splitlines()
    except (UnicodeDecodeError, OSError):
        continue
    for l in lignes:
        if '"outils"' not in l:
            continue
        try:
            r = json.loads(l)
        except ValueError:
            continue
        outils = ((r.get("trace") or {}) if isinstance(r, dict) else {}).get("outils") or []
        if not outils:
            continue
        lu, tours = True, tours + 1
        for o in outils:
            a = o.get("arguments")
            if isinstance(a, str):
                try:
                    a = json.loads(a)
                except ValueError:
                    continue
            if not isinstance(a, dict):
                continue
            if (o.get("nom") == "chercher_formations" and a.get("intitule_contient")) or o.get("nom") == "trouver_formation":
                cle = json.dumps([o["nom"], a], ensure_ascii=False, sort_keys=True)
                vus.setdefault(cle, {"nom": o["nom"], "arguments": a, "occurrences": 0, "exemple": f"{p.relative_to(racine)}:{r.get('id')}.{r.get('turn')}"})
                vus[cle]["occurrences"] += 1
    fichiers += lu
sortie.write_text(json.dumps(list(vus.values()), ensure_ascii=False, indent=1), encoding="utf-8")
print(f"fichiers avec traces : {fichiers}, tours : {tours}, appels uniques : {len(vus)}",
      {n: sum(v['nom'] == n for v in vus.values()) for n in ('chercher_formations', 'trouver_formation')})
