"""Ordre 2026-10-13-1117, étape 1 : appels v2i archivés rendus en filtre_invalide, rejoués sur main et la base gelée, et
classés par le filtre qui refuse (commune, filière, autre). usage : python -I erreurs_filtre.py <racine_depot> <base>"""
import glob
import json
import sys
from collections import Counter

sys.path.insert(0, sys.argv[1])
from src.v2.outils import Outils  # noqa: E402

o = Outils(chemin_base=sys.argv[2], conversation=True, fil=True)
o.activer_metiers(v06=True)
vus = {}
for f in glob.glob(sys.argv[1] + "/results/multiversion/**/*.jsonl", recursive=True):
    if "export" in f:
        continue
    for ligne in open(f, encoding="utf-8", errors="ignore"):
        try:
            r = json.loads(ligne)
        except ValueError:
            continue
        if not isinstance(r, dict) or not str(r.get("version", "")).startswith("v2i"):
            continue
        for x in (r.get("trace") or {}).get("outils") or []:
            if x.get("erreur") != "filtre_invalide":
                continue
            a = json.loads(x["arguments"]) if isinstance(x.get("arguments"), str) else x.get("arguments")
            k = json.dumps([x["nom"], a], ensure_ascii=False, sort_keys=True)
            if k not in vus:
                res = o.executer(x["nom"], a)
                vus[k] = (res.erreur, (res.texte or "")[:140])
motifs = Counter()
for k, (e, t) in vus.items():
    cat = "commune" if "commune" in t.lower() else ("filière" if "fili" in t.lower() else "autre")
    motifs[cat] += 1
    print(cat, "|", k[:150], "|", e, "|", t.replace("\n", " ")[:140])
print("par motif (appels uniques) :", dict(motifs))
