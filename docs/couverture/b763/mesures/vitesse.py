"""B763, temps 2 : vitesse de `trouver_formation` avant (levier `nom_parcoursup_non_lu`) et après, sur 200 requêtes.

    PYTHONPATH=. .venv/bin/python docs/couverture/b763/mesures/vitesse.py

Requêtes : 100 du jeu de programmes (formes B puis A, une sur quatre) et 100 du témoin, dans l'ordre des fichiers.
Les deux outils vivent dans le même processus ; chaque requête est jouée par l'un puis l'autre, l'ordre alterné d'une
requête à la suivante, pour que la charge de la machine pèse autant des deux côtés. Index construit une fois chacun.
"""
import json
import os
import statistics
import time

from src.v2.outils import Outils


def ouvrir(levier):
    os.environ.pop("ORIENTIA_SABOTAGE_V2", None)
    if levier:
        os.environ["ORIENTIA_SABOTAGE_V2"] = levier
    t = time.perf_counter()
    x = Outils(conversation=True, fil=True, l4=True)
    x.activer_metiers(v06=True); x.activer_lot_v2(); x.activer_licence_pro(); x.activer_perimetre()
    x.index  # noqa: B018
    os.environ.pop("ORIENTIA_SABOTAGE_V2", None)
    return x, time.perf_counter() - t


avant, ouv_avant = ouvrir("nom_parcoursup_non_lu")
apres, ouv_apres = ouvrir(None)
jp = json.load(open("docs/couverture/b763/mesures/jeu_programmes.json"))["requetes"]
jt = json.load(open("docs/couverture/b763/mesures/jeu_temoin.json"))["appels"]
textes = [q["requete"] for q in jp if q["forme"] in ("B", "A")][::4][:100]
textes += [a["args"]["texte"] for a in jt if a["outil"] == "trouver_formation" and a["args"].get("texte")][:100]
args = [{"texte": t} for t in textes]
d = {"avant": [], "apres": []}
for k, a in enumerate(args):
    for nom, x in ((("avant", avant), ("apres", apres)) if k % 2 == 0 else (("apres", apres), ("avant", avant))):
        t = time.perf_counter(); x.executer("trouver_formation", a); d[nom].append(time.perf_counter() - t)
r = {n: {"n": len(v), "total_s": round(sum(v), 2), "mediane_ms": round(statistics.median(v) * 1000, 1),
         "p90_ms": round(sorted(v)[int(len(v) * 0.9)] * 1000, 1), "max_ms": round(max(v) * 1000, 1)} for n, v in d.items()}
r["ouverture_s"] = {"avant": round(ouv_avant, 1), "apres": round(ouv_apres, 1)}
print(json.dumps(r, ensure_ascii=False))
