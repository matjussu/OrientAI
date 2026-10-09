"""Compare les sorties archivées d'un banc (ou un rejeu A) à un rejeu B. Usage : comparer.py <A: reponses... | rejeu.json> -- <rejeu_B.json>
Si A est un fichier de réponses, la sortie archivée de chaque appel sert de référence."""
import json, sys
args = sys.argv[1:]; i = args.index("--"); A, B = args[:i], json.load(open(args[i + 1], encoding="utf-8"))
ref = {}
for f in A:
    d = json.load(open(f, encoding="utf-8"))
    if "conversations" in d:
        for c in d["conversations"]:
            for t in c["tours"]:
                for k, a in enumerate(t.get("outils") or []):
                    ref[f"p{d['passe']}.{c['id']}.{t['message']}#{k}"] = {"nom": a["nom"], "texte": a.get("texte"), "erreur": a.get("erreur")}
    else:
        ref.update(d)
diff, comparables, non = [], 0, 0
for cle, b in B.items():
    a = ref.get(cle)
    if a is None or b.get("non_rejoue") or a.get("non_rejoue") or "exception" in b or "exception" in a:
        non += 1
        if "exception" in b: print("EXCEPTION", cle, b["exception"][:200])
        continue
    comparables += 1
    if (a.get("texte"), a.get("erreur")) != (b.get("texte"), b.get("erreur")):
        diff.append(cle)
print(f"{comparables} comparables, {non} non comparables, {len(diff)} diffèrent")
for c in diff: print("  ", c, B[c]["nom"])
