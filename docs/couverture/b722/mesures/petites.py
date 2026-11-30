"""Rangs du jeu complémentaire (jeu_petites.py) sous l'ordre d'avant (levier ordre_par_id) et sous R1 (code du lot).
Rejeu gratuit, sans modèle. Usage : .venv/bin/python docs/couverture/b722/mesures/petites.py PASSE [sortie.json]
(passe 1 : 5_petites.txt ; passe 2 : 6_petites_passe2.txt)."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from banc import BASE, construire, jouer     # noqa: E402  (banc retire le levier à l'import)
from jeu_petites import QUOTAS, candidats    # noqa: E402

o = construire()
lignes, ecartes, sortie = [], {}, []
PASSE = int(sys.argv[1])
for t, liste in candidats(BASE, PASSE).items():
    pris = 0
    ecartes[t] = 0
    for c in liste:
        if pris == QUOTAS[t]:
            break
        os.environ["ORIENTIA_SABOTAGE_V2"] = "ordre_par_id"
        r0, ids0 = jouer(o, c["args"], f"je cherche {c['args']['intitule_contient']} en {c['args']['regions'][0]}")
        if r0.meta.get("nb_resultats", 0) <= c["args"]["limite"]:
            ecartes[t] += 1                       # liste non coupée : l'ordre ne change pas ce que le modèle voit
            continue
        os.environ.pop("ORIENTIA_SABOTAGE_V2")
        r1, ids1 = jouer(o, c["args"], f"je cherche {c['args']['intitule_contient']} en {c['args']['regions'][0]}")
        assert sorted(ids0) == sorted(ids1), c   # même ensemble : seul l'ordre change
        k0 = ids0.index(c["id"]) + 1 if c["id"] in ids0 else None
        k1 = ids1.index(c["id"]) + 1 if c["id"] in ids1 else None
        pris += 1
        # Vue = dans la liste montrée, lue par le rang (r.ids porte aussi les blocs d'école ajoutés après la liste).
        lim = c["args"]["limite"]
        v0, v1_ = bool(k0 and k0 <= lim), bool(k1 and k1 <= lim)
        sortie.append({**c, "n": len(ids1), "rang_avant": k0, "rang_r1": k1, "vue_avant": v0, "vue_r1": v1_})
        print(f"{t:8} {c['id']:12} n={len(ids1):<4} avant={k0!s:>4} {'vue' if v0 else '   '}  "
              f"R1={k1!s:>4} {'vue' if v1_ else '   '}  {c['args']['intitule_contient'][:40]} / "
              f"{c['args']['regions'][0]}")
os.environ.pop("ORIENTIA_SABOTAGE_V2", None)
va, v1 = sum(x["vue_avant"] for x in sortie), sum(x["vue_r1"] for x in sortie)
print(f"\n{len(sortie)} cas ; attendue vue : avant {va}, R1 {v1} ; tirages écartés (liste non coupée) : {ecartes}")
if len(sys.argv) > 2:
    json.dump({"cas": sortie, "ecartes": ecartes}, open(sys.argv[2], "w"), ensure_ascii=False, indent=1)
