"""M17 / G3-07 : arrondi de src/v2/sante.py (_pct) contre l'arrondi au demi supérieur de la valeur du tableur SIES."""
import json, sys
from decimal import Decimal, ROUND_HALF_UP
sys.path.insert(0, ".")
from src.v2 import sante as st
d = json.load(open("src/v2/sante_chaine.json"))["national"]
cas = [(f"{v}.{k}", c["valeur"]) for v, x in d["par_voie"].items() for k, c in x.items()]
cas += [(f"LAS.majeure.{x['discipline']}", x["admis_1_ou_2_ans"]["valeur"]) for x in d["par_majeure_las"]["lignes"]]
ecarts = 0
for nom, val in cas:
    rendu = st._pct(st._taux({"valeur": val}))
    publie = str(Decimal(str(val)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)).replace(".", ",")
    if publie not in rendu:
        ecarts += 1
        print(f"ECART {nom}: tableur {val} -> rendu {rendu!r}, arrondi au demi supérieur {publie}")
print(f"{len(cas)} valeurs, {ecarts} écart(s)")
