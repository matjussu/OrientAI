"""Mesure B771 (30/11) : lignes servies des 9 distributions de SCEI, abréviations de voie, lignes d'une école à plusieurs
lignes, avec la clé du code (src/v2/prepas.py). Lancement depuis la racine du dépôt : python -m ou python -I avec
sys.path ; sortie : b771_mesure.txt."""
import sys
sys.path.insert(0, ".")
from src.v2 import prepas as p
tot = abr = mul = 0
for fil, f in p.SCEI["filieres"].items():
    n, aff = p._lignes_par_ecole(f)
    print(f"{fil}: {sum(n.values())} lignes, {len(n)} clés d'école, {sum(1 for v in n.values() if v > 1)} à plusieurs lignes")
    for x in f["premieres"]:
        tot += 1
        a = any(p._abreviation_voie(m) for m in x["ecole"].split())
        abr += a
        m = p._marque_ecole(x["ecole"], fil, n, aff)
        mul += bool(m)
        print(f"   {x['integres']:4} {'ABR' if a else '   '} {x['ecole']}{m}")
print(f"servies {tot} ; abréviation {abr} ; marquées {mul}")
