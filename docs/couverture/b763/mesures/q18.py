"""B763, temps 2 : ce que R1L3 fait des appels de Q18 (« Le bachelor de l'ESSEC... »), avant (levier) et après.

    PYTHONPATH=. .venv/bin/python docs/couverture/b763/mesures/q18.py

Appels : ceux de Q18 dans les bancs de novembre (`moteur-b722/docs/couverture/b722/mesures/appels.json`, train 1 du
17/11 ; trace du 30/11 `results/multiversion/2026-11-30_b722_q18`). Pour chaque appel : texte rendu identique ou non
avant et après, et rangs des fiches ESSEC (établissement ou nom Parcoursup) dans les lignes rendues.
"""
import json
import os
import re

from src.v2.outils import Outils

APPELS = [("chercher_formations", {"intitule_contient": "bachelor", "limite": 30}),
          ("chercher_formations", {"intitule_contient": "ESSEC", "limite": 20}),
          ("chercher_formations", {"intitule_contient": "BBA", "limite": 20}),
          ("trouver_formation", {"texte": "ESSEC Bachelor"})]


def ouvrir(levier):
    os.environ.pop("ORIENTIA_SABOTAGE_V2", None)
    if levier:
        os.environ["ORIENTIA_SABOTAGE_V2"] = levier
    x = Outils(conversation=True, fil=True, l4=True)
    x.activer_metiers(v06=True); x.activer_lot_v2(); x.activer_licence_pro(); x.activer_perimetre()
    x.index  # noqa: B018
    os.environ.pop("ORIENTIA_SABOTAGE_V2", None)
    return x


res = {}
for nom, x in (("avant", ouvrir("nom_parcoursup_non_lu")), ("apres", ouvrir(None))):
    essec = {f["id"] for f in x.index
             if "essec" in " ".join(filter(None, [f["etablissement"] or "", *(f["nom_parcoursup"] or ())])).lower()}
    for outil, a in APPELS:
        t = x.executer(outil, a).texte or ""
        ids = re.findall(r"^- \[([^\]]+)\]", t, re.M)
        res.setdefault(json.dumps([outil, a], ensure_ascii=False), {})[nom] = (t, [k + 1 for k, i in enumerate(ids) if i in essec], len(ids))
for k, v in res.items():
    print(json.dumps({"appel": json.loads(k), "texte_identique": v["avant"][0] == v["apres"][0],
                      "lignes": v["apres"][2], "rangs_essec_avant": v["avant"][1], "rangs_essec_apres": v["apres"][1]},
                     ensure_ascii=False))
