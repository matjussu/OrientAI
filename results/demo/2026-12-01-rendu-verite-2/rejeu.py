"""Rejeu gratuit hors ligne du lot rendu vérité 2 : sorties d'outil des tours du banc vérité (30/11) où B771, B38, B772
et B780 ont été vus. Usage : rejeu.py RACINE_CODE BASE SORTIE. Base attendue 9956b97769a3."""
import hashlib, json, sys
from pathlib import Path
racine, base, sortie = sys.argv[1:4]
sys.path.insert(0, racine)
assert hashlib.sha256(Path(base).read_bytes()).hexdigest()[:12] == "9956b97769a3"
from src.eval.couverture.acces import outils_servis
from src.v2.pipeline import EtatConversation
o = outils_servis(base)
APPELS = [("P2__t1 (B771, B38)", "suites", {"mention": "MPSI"}),
          ("Q5__t1 (B772)", "lire_fiche", {"ids": ["psup:28564", "psup:27793"], "detail": True}),
          ("V-INF-05__t1 (B780)", "lire_fiche", {"ids": ["psup:130", "psup:167", "psup:23855", "psup:14836", "psup:47254"], "detail": True}),
          ("V-INF-05__t2 (B780)", "lire_fiche", {"ids": ["psup:23855", "psup:14836", "psup:130", "psup:167"], "detail": True})]
out = []
for nom, outil, args in APPELS:
    t = o.executer(outil, json.dumps(args, ensure_ascii=False), EtatConversation()).texte
    out.append(f"## {nom} : {outil} {json.dumps(args, ensure_ascii=False)}\n{t}\n")
Path(sortie).write_text("\n".join(out), encoding="utf-8")
print("ok", sortie, sum(len(x) for x in out))
