"""Liens au statut valide dans la nouvelle base, absents (même de, vers, nature, statut) de la base de prod.
Usage : python audit_valides.py <base_prod> <base_nouvelle>"""
import sqlite3, sys
from collections import Counter
REQ = "SELECT de, vers, nature, statut, regle_id, relu_par FROM lien WHERE statut = 'valide'"
ouvrir = lambda b: sqlite3.connect(f"file:{b}?mode=ro", uri=True)
prod = {r[:4] for r in ouvrir(sys.argv[1]).execute(REQ)}
nouv = list(ouvrir(sys.argv[2]).execute(REQ))
neufs = [r for r in nouv if r[:4] not in prod]
print(f"valide : prod {len(prod)}, nouvelle {len(nouv)}, neufs {len(neufs)}")
for (regle, rp, nat), n in sorted(Counter((r[4], r[5], r[2]) for r in neufs).items()):
    ex = next(r for r in neufs if (r[4], r[5], r[2]) == (regle, rp, nat))
    print(f"{n:5d}  {regle} | {nat} | {rp} | ex. {ex[0]} -> {ex[1]}")
# Et l'inverse : des valides de prod disparus.
nv = {r[:4] for r in nouv}
print("valides de prod absents de la nouvelle :", len(prod - nv))
