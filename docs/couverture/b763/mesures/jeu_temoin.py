"""B763, temps 1 : jeu témoin, des recherches existantes qui ne doivent pas bouger, ÉCRIT AVANT TOUTE RÈGLE.

    PYTHONPATH=. .venv/bin/python docs/couverture/b763/mesures/jeu_temoin.py <trace_tests.jsonl> <sortie.json>

Deux sources, extraites par script (règle 13, iii) :
  - bancs de novembre : chaque appel `trouver_formation`, et `chercher_formations` avec `intitule_contient`, des traces
    `results/multiversion/2026-11-*/*.jsonl` (hors `chatgpt` et `lecture__`, comme l'extracteur de B722) ;
  - tests : chaque appel des mêmes outils joué par les 22 fichiers de tests qui nomment `trouver_formation`, enregistré
    par un plugin pytest qui enveloppe les deux méthodes (`b763_trace.py`, hors dépôt) ; les appels joués sous un
    levier `ORIENTIA_SABOTAGE_V2` sont écartés (ils ne décrivent pas le comportement servi).
Dédoublonnage sur (outil, arguments).
"""
import glob
import json
import sys


def main(trace: str, sortie: str) -> None:
    vus, appels = set(), []

    def ajouter(outil, args, source):
        if isinstance(args, str):
            try:
                args = json.loads(args)
            except json.JSONDecodeError:
                return
        if outil == "chercher_formations" and not args.get("intitule_contient"):
            return
        cle = (outil, json.dumps(args, sort_keys=True, ensure_ascii=False))
        if cle not in vus:
            vus.add(cle)
            appels.append({"outil": outil, "args": args, "source": source})

    for f in sorted(glob.glob("results/multiversion/2026-11-*/*.jsonl")):
        if "chatgpt" in f or "lecture__" in f:
            continue
        for line in open(f):
            d = json.loads(line)
            for x in (d.get("trace") or {}).get("outils") or []:
                if x["nom"] in ("trouver_formation", "chercher_formations"):
                    ajouter(x["nom"], x.get("arguments") or {}, f"banc:{f.split('/')[2]}:{d.get('id')}")
    nb_bancs = len(appels)
    for line in open(trace):
        d = json.loads(line)
        if not d.get("sabotage"):
            ajouter(d["outil"], d["args"], f"test:{d['test']}")
    json.dump({"bancs": nb_bancs, "tests": len(appels) - nb_bancs, "appels": appels}, open(sortie, "w"),
              ensure_ascii=False, indent=1)
    print(nb_bancs, "appels de bancs ;", len(appels) - nb_bancs, "appels de tests en plus")


if __name__ == "__main__":
    main(*sys.argv[1:])
