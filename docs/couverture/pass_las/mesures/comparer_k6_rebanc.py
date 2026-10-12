"""K6 du rebanc PASS/LAS : compare, appel par appel, le rejeu sur le code et la base de prod (edd5e5192553, 943d7a1d9d2d)
et le rejeu sur le code et la base du lot (d3d02d57d1fa, 3b0cd297de49), produits par rejeu_rebanc_k6.py. Les tours
P1 à P11 (prépas, hors santé) ne doivent pas changer ; les tours santé changent par construction (pas de chaîne
santé sur main).

    python3 -I comparer_k6_rebanc.py rejeu_rebanc_k6_edd5e5192553.json rejeu_rebanc_k6_d3d02d57d1fa.json
"""
import collections
import json
import sys

a, b = (json.load(open(p, encoding="utf-8")) for p in sys.argv[1:3])
compte, changes_p = collections.Counter(), []
assert len(a["tours"]) == len(b["tours"]) == 75
for ta, tb in zip(a["tours"], b["tours"]):
    assert ta["tour"] == tb["tour"]
    for x, y in zip(ta["appels"], tb["appels"]):
        assert (x["nom"], x["arguments"]) == (y["nom"], y["arguments"])
        groupe = "P" if ta["tour"].startswith("P") else "S"
        compte[f"{groupe} {x['nom']} {'identique' if x['texte'] == y['texte'] else 'change'}"] += 1
        if groupe == "P" and x["texte"] != y["texte"]:
            changes_p.append({"tour": ta["tour"], "outil": x["nom"], "arguments": x["arguments"]})
json.dump({"code_avant": a["code"], "code_apres": b["code"], "comptes": dict(sorted(compte.items())),
           "appels_P": sum(v for k, v in compte.items() if k.startswith("P ")), "changes_P": changes_p},
          sys.stdout, ensure_ascii=False, indent=1)
