"""Lot B de la sonde : les 12 questions du banc éclaireur A du 02/11 (bras `prod`, v2t) et les outils de leur tour.

Source : `results/un_coup/2026-11-02_eclaireur_a/tours.jsonl` de la branche `feat/archi-un-coup` (non fusionnée), lue par
`git show`. Usage : git -C <moteur> show origin/feat/archi-un-coup:results/un_coup/2026-11-02_eclaireur_a/tours.jsonl \
  | python3 -I extraire_lot_b.py > lot_b_reference.json
"""
import json
import sys

out = []
for ligne in sys.stdin:
    d = json.loads(ligne)
    if d["bras"] != "prod":
        continue
    out.append({"id": d["id"], "question": d["question"], "history": d["history"], "latence_s": d["latence_s"],
                "appels": [{"fin": a.get("fin"), "secondes": a.get("secondes")} for a in d["appels"]],
                "outils": [{"nom": o["nom"], "arguments": o["arguments"], "execute": o.get("execute"),
                            "erreur": o.get("erreur")} for o in d["trace"]["outils"]]})
assert len(out) == 12, len(out)
json.dump({"source": "origin/feat/archi-un-coup:results/un_coup/2026-11-02_eclaireur_a/tours.jsonl, bras prod",
           "tours": out}, sys.stdout, ensure_ascii=False, indent=1)
