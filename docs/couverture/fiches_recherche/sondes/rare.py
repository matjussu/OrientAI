"""Pour chaque appel chercher_connaissance de rendus.py : termes discriminants, fréquence dans les titres, terme le plus rare."""
import json, os, sys, re
sys.path.insert(0, os.getcwd())
from src.eval.couverture.acces import outils_servis
from src.v2 import ecoles as ec
from src.v2.connaissance import _contient
o = outils_servis(sys.argv[1])
src = open(sys.argv[2]).read()
for qid, nom, args in eval(src.split("APPELS = ")[1].split("\n]\n")[0] + "\n]"):
    if nom != "chercher_connaissance":
        continue
    ts = ec._termes_discriminants(o, args["question"])
    titres = list(o.fiches_titre.values())
    print(f"{qid:24} rare={ec.terme_le_plus_rare(o, ts)!s:12} " + " ".join(f"{t}:{sum(_contient(x, t) for x in titres)}" for t in ts))
