"""Lecture de l'éclaireur du lot insertion : question, réponse rendue, outils appelés, phrases retirées, garanties.
    python3 -I lire_eclaireur.py reponses_eclaireur_insertion_v2i.json > lecture_eclaireur.txt"""
import json, sys
d = json.load(open(sys.argv[1], encoding="utf-8"))
for c in d["conversations"]:
    for t in c["tours"]:
        outils = [(o["nom"], json.dumps(o["arguments"], ensure_ascii=False)) for o in t.get("outils") or []]
        print(f"===== {c['id']}.{t['message']} ({t['cout_facture_usd']} USD facturés)")
        print("Q :", t["question"])
        print("outils :", "; ".join(f"{n} {a}" for n, a in outils))
        print("phrases retirées :", t.get("phrases_retirees"), "| garanties :",
              {k: t[k] for k in t if k.startswith("garantie_")})
        print(t["reponse_rendue"]); print()
