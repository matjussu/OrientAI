"""Sorties d'outil locales (aucun modèle) : code = cwd, base = argv[1]. argv[2] = JSON [[outil, args], ...]."""
import json, os, sys
sys.path.insert(0, os.getcwd())
for k in ("ORIENTIA_SABOTAGE_V2", "ORIENTIA_SABOTAGE_PROD"):
    os.environ.pop(k, None)
from src.eval.couverture.acces import outils_servis
o = outils_servis(sys.argv[1])
o.activer_memoire(); o.activer_licence_pro()
for outil, args in json.loads(sys.argv[2]):
    r = o.executer(outil, args)
    t = getattr(r, "texte", r) if not isinstance(r, str) else r
    print(f"===== {outil} {json.dumps(args, ensure_ascii=False)}\n{t}")
