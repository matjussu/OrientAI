"""Fréquence des thèmes de défauts par modèle, en réponses distinctes. Un défaut de doute ne compte pas. Sortie : `themes/frequences.json` et `.txt`."""
import json
from collections import defaultdict
from pathlib import Path
ICI = Path(__file__).parent
B = [json.loads(l) for l in open(ICI.parent / "defauts_bruts.jsonl")]
T = {}
for f in sorted((ICI / "sorties").glob("*.json")):
    T.update({int(k): v for k, v in json.loads(f.read_text()).items()})
assert len(T) == len(B), (len(T), len(B))
for k, b in enumerate(B):
    b["theme"] = T[k]
(ICI / "defauts_themes.jsonl").write_text("\n".join(json.dumps(b, ensure_ascii=False) for b in B) + "\n")
GR = {"grave": 3, "moyen": 2, "mineur": 1}
par = defaultdict(lambda: defaultdict(lambda: defaultdict(dict)))   # theme -> cadre/modele -> id -> juge -> gravite max
for b in B:
    if b["gravite"] == "doute":
        continue
    k = ("seule" if b["cadre"] == "seule" else b["modele"])
    g = par[b["theme"]][k][b["id"]]
    g[b["juge"]] = max(g.get(b["juge"], 0), GR.get(b["gravite"], 1))
lignes = ["Réponses distinctes touchées, sur 125 paires (Large 4 | GLM) et 38 lues seules (Large 4). 'un' : au moins un juge ; 'deux' : les deux juges ; 'graves' : un juge au moins en grave.", "",
          "| Thème | L4 un | L4 deux | L4 graves | GLM un | GLM deux | GLM graves | seules un | seules deux |", "|---|---|---|---|---|---|---|---|---|"]
out = {}
for th in sorted(par, key=lambda t: -len(par[t]["l4"])):
    d = {}
    for k in ("l4", "ref", "seule"):
        x = par[th][k]
        d[k] = {"un": sorted(x), "deux": sorted(i for i, v in x.items() if len(v) == 2), "graves": sorted(i for i, v in x.items() if max(v.values()) == 3)}
    out[th] = d
    lignes.append(f"| {th} | {len(d['l4']['un'])} | {len(d['l4']['deux'])} | {len(d['l4']['graves'])} | {len(d['ref']['un'])} | {len(d['ref']['deux'])} | {len(d['ref']['graves'])} | {len(d['seule']['un'])} | {len(d['seule']['deux'])} |")
(ICI / "frequences.json").write_text(json.dumps(out, ensure_ascii=False, indent=0))
(ICI / "frequences.txt").write_text("\n".join(lignes) + "\n")
print("\n".join(lignes))
