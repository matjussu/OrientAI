"""B72, phase 2 : rejoue les appels de recherche archivés (inventaire_b72.py) sur un code donné et écrit, pour chacun,
la sortie complète de l'outil (texte, ids, valeurs, meta, erreur). Deux passages, l'un sur `git archive` de main, l'autre
sur la branche, se comparent à l'octet (compare_rejeu_b72.py). Lecture seule, aucun modèle.
usage : python rejeu_b72.py <racine_code> <base.sqlite> <appels.json> <sortie.json>"""
import json
import sys

racine, base, f_appels, f_sortie = sys.argv[1:5]
sys.path.insert(0, racine)
from src.v2.outils import Outils  # noqa: E402

assert Outils.__module__ and sys.modules["src.v2.outils"].__file__.startswith(racine), "code chargé hors de la racine"
o = Outils(chemin_base=base, conversation=True, fil=True)
o.activer_metiers(v06=True)
out = {}
for a in json.load(open(f_appels, encoding="utf-8")):
    r = o.executer(a["nom"], a["arguments"])
    out[json.dumps([a["nom"], a["arguments"]], sort_keys=True, ensure_ascii=False)] = json.dumps(
        {"texte": r.texte, "ids": r.ids, "valeurs": r.valeurs, "meta": r.meta, "erreur": r.erreur},
        sort_keys=True, ensure_ascii=False, default=str)
json.dump(out, open(f_sortie, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print(f"{len(out)} appels rejoués avec {sys.modules['src.v2.outils'].__file__}")
