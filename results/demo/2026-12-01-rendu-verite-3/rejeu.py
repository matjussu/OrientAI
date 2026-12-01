"""Rejeu gratuit hors ligne du lot rendu vérité 3 : sorties d'outil des tours de l'éclaireur du train complet (01/12) où
B794 (P2) et B795 (T-B490) ont été vus, plus deux fiches témoins de B795 (capacité d'un master, champs santé).
Usage : rejeu.py RACINE_CODE BASE SORTIE. Base attendue 06178b961537 (celle du train)."""
import hashlib, json, sys
from pathlib import Path
racine, base, sortie = sys.argv[1:4]
sys.path.insert(0, racine)
assert hashlib.sha256(Path(base).read_bytes()).hexdigest()[:12] == "06178b961537"
from src.eval.couverture.acces import outils_servis
from src.v2.pipeline import EtatConversation
o = outils_servis(base)
APPELS = [("P2__t1 (B794)", "suites", {"mention": "MPSI"}),
          ("T-B490__t1 (B795)", "lire_fiche", {"ids": ["psup:11817"], "detail": True}),
          ("témoin B795, capacité d'un master", "lire_fiche", {"ids": ["mm:0900816N1CXR"], "detail": True}),
          ("témoin B795, champs santé", "lire_fiche", {"ids": ["psup:50641"], "detail": True}),
          ("témoin B795, exclusion candidats classés", "lire_fiche", {"ids": ["psup:15306"], "detail": True})]
out = []
for nom, outil, args in APPELS:
    t = o.executer(outil, json.dumps(args, ensure_ascii=False), EtatConversation()).texte
    out.append(f"## {nom} : {outil} {json.dumps(args, ensure_ascii=False)}\n{t}\n")
Path(sortie).write_text("\n".join(out), encoding="utf-8")
print("ok", sortie, sum(len(x) for x in out))
