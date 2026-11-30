"""B732 sur toutes les paires licence + LAS : pour chaque paire, la liste « types licence » de la commune de la licence
(même ensemble que chercher_formations types ["licence"] communes [X] : la licence comprend les LAS), limite 20."""
import sys, os, collections
sys.path.insert(0, os.path.dirname(__file__))
from regles import REGLES, SOEUR, PLACES, con
paires = [(l, las) for las, ls in SOEUR.items() for l in ls]
insee = {i: c for i, c in con.execute("SELECT id, code_insee FROM lieu WHERE rang = (SELECT MIN(rang) FROM lieu l2 WHERE l2.id = lieu.id)")}
par_commune = collections.defaultdict(list)
for i, c in con.execute("SELECT DISTINCT f.id, l.code_insee FROM formation f JOIN lieu l ON l.id=f.id WHERE f.type IN ('licence','las') AND f.espace IN ('psup','psup_app') ORDER BY f.id"):
    par_commune[c].append(i)
print(len(paires), "paires ;", sum(PLACES.get(las, 0) > PLACES.get(l, 0) for l, las in paires), "où la LAS a plus de places que sa licence ;",
      sum(PLACES.get(l) is None for l, _ in paires), "licences sans places 2025")
for nom in ["R0 id (actuel)", "R3a id + licence avant sa LAS", "R1 places", "R1 places + LAS rattachée"]:
    cachee = invisible = las_avant = 0
    for l, las in paires:
        ids = sorted(set(par_commune[insee[l]]))
        o = REGLES[nom](ids, "")
        vis = set(o[:20])
        rang = {i: k for k, i in enumerate(o)}
        if l not in vis: invisible += 1
        if l not in vis and las in vis: cachee += 1
        if las in rang and rang[las] < rang[l]: las_avant += 1
    print(f"{nom:36} licence hors des 20 : {invisible:4}   dont LAS visible et licence non : {cachee:4}   LAS avant sa licence : {las_avant}")
