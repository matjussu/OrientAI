import json, glob, sys
out = []
for f in sorted(glob.glob("results/multiversion/2026-11-1[5-9]*/*.jsonl") + glob.glob("results/multiversion/2026-11-2*/*.jsonl")):
    if "chatgpt" in f or "lecture__" in f:
        continue
    for i, line in enumerate(open(f)):
        d = json.loads(line)
        for o in (d.get("trace") or {}).get("outils") or []:
            if o["nom"] == "chercher_formations":
                m = o.get("meta") or {}
                out.append({"fichier": f, "ligne": i, "qid": d["id"], "question": d["question"], "args": o["arguments"],
                            "nb": m.get("nb_resultats"), "tronque": m.get("tronque"), "ids_rendus": o.get("ids_rendus"),
                            "designees": d["trace"].get("designees")})
json.dump(out, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
print(len(out), "appels ;", sum(1 for x in out if x["tronque"]), "tronqués")
print(json.dumps(out[0]["args"], ensure_ascii=False), list((out[0]).keys()))
