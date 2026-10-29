"""Inventaire du lot L4 : fiches Parcoursup absentes de la base L3, par filière et par type.

Lecture seule. Usage : python3 -I docs/couverture/l4/inventaire_l4.py <base.sqlite> <dossier data/raw> <sortie.json>
Mesure de référence du lot (ordre 2026-10-27-1555) : l'inventaire du 27/10 comptait contre la base v2p, celui-ci contre
la base L3. Pour les écoles d'ingénieurs, compte aussi les diplômes d'ingénieur Onisep (`ideo_actions_es.csv`, type
« diplôme d'ingénieur ») à la même UAI : un seul diplôme rend la spécialité lisible sans la deviner, plusieurs non.
"""
import collections
import csv
import json
import sqlite3
import sys

FICHIERS = (("parcoursup_2025.csv", "psup"), ("parcoursup_apprentissage_2025.csv", "psup_app"))


def main(base, raw, sortie):
    c = sqlite3.connect(f"file:{base}?mode=ro&immutable=1", uri=True)
    ids = {r[0] for r in c.execute("select id from formation")}
    par_fili = collections.Counter()
    par_type = collections.defaultdict(collections.Counter)
    ingenieurs = []
    for fichier, espace in FICHIERS:
        with open(f"{raw}/{fichier}", encoding="utf-8-sig") as f:
            for x in csv.DictReader(f, delimiter=";"):
                if f"{espace}:{x['cod_aff_form']}" in ids:
                    continue
                par_fili[f"{espace}|{x['fili']}"] += 1
                par_type[f"{espace}|{x['fili']}"][x["form_lib_voe_acc"]] += 1
                if x["fili"] == "Ecole d'Ingénieur":
                    ingenieurs.append(x)
    onisep = collections.defaultdict(set)
    with open(f"{raw}/onisep/ideo_actions_es.csv", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f, delimiter=";"):
            if r["FOR type"] == "diplôme d'ingénieur":
                onisep[r["ENS code UAI"]].add(r["Formation (FOR) libellé"])
    uai = collections.Counter()
    for x in ingenieurs:
        n = len(onisep.get(x["cod_uai"], ()))
        uai["0" if n == 0 else "1" if n == 1 else "2+"] += 1
    json.dump({
        "base": base, "manque_total": sum(par_fili.values()),
        "par_filiere": dict(par_fili.most_common()),
        "par_type": {k: dict(v.most_common()) for k, v in sorted(par_type.items())},
        "ingenieurs": {
            "manquants": len(ingenieurs),
            "par_niveau": dict(collections.Counter(x["fil_lib_voe_acc"] for x in ingenieurs)),
            "diplomes_onisep_a_l_uai": dict(uai),
        },
    }, open(sortie, "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main(*sys.argv[1:4])
