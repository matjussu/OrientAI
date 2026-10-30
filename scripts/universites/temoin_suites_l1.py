"""B324 (lot Dauphine) : témoin au niveau de l'outil, avant le code du lot. Construit Outils comme le serveur v2s
(src/api/v2.py:466-472 : conversation, fil, l4, metiers v06, perimetre) et appelle suites et metiers.
Usage : PYTHONPATH=. python scripts/universites/temoin_suites_l1.py <base.sqlite>  (charge la base complète : passe par le tour)
Attendu en ROUGE avant le lot : suites(psup:25821) sans suite. Contrôle positif : suites(psup:10001)."""
import json, sys, time, resource
from pathlib import Path
from src.v2.outils import Outils

base = Path(sys.argv[1])
t = time.time()
o = Outils(chemin_base=base, conversation=True, fil=True, l4=True)
o.activer_metiers(v06=True)
o.activer_perimetre()
out = {"base": str(base), "construction_s": round(time.time() - t, 1)}
for nom, args in [("suites", {"id": "psup:25821"}), ("suites", {"id": "psup:25822"}), ("suites", {"id": "psup:10001"}),
                  ("metiers", {"id": "psup:25821"}), ("metiers", {"id": "psup:10001"})]:
    r = o.executer(nom, args)
    out[f"{nom} {args['id']}"] = {"meta": {k: (v if not isinstance(v, list) else len(v)) for k, v in (r.meta or {}).items()},
                                  "texte": r.texte[:400]}
out["rss_max_mo"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024
print(json.dumps(out, ensure_ascii=False, indent=1))
