"""Relève, dans les archives de rebanc, les tours de conversation qui touchent un CS : question, appels d'outils
(nom, arguments, 1re ligne de sortie), et si la réponse dit une durée."""
import glob, json, re, sys
for f in sorted(glob.glob("results/demo/2026-10-08-*/reponses_*.json")):
    d = json.load(open(f, encoding="utf-8"))
    for c in d.get("conversations", []):
        convo_cs = False
        for t in c["tours"]:
            q = t["question"]
            if re.search(r"certificat|\bCS\b|services numériques", q, re.I): convo_cs = True
            if not convo_cs: continue
            print(f"\n== {f.split('/')[-1]} {c['id']} m{t['message']} : {q}")
            for o in t.get("outils") or []:
                print(f"   -> {o['nom']} {json.dumps(o['arguments'], ensure_ascii=False)} | {(o.get('texte') or o.get('erreur') or '')[:140]!r}")
            r = t.get("reponse_rendue") or t.get("reponse") or ""
            dur = re.findall(r"[^.\n]*(?:dur[ée]e?|\b1 an\b|\ben un an\b|\bdure\b)[^.\n]*", r, re.I)
            print("   durée dans la réponse :", [x.strip()[:160] for x in dur][:3])
