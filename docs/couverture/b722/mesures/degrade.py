import json, sys, os, sqlite3, statistics
sys.path.insert(0, os.path.dirname(__file__))
from regles import REGLES, PLACES, INFO, con
REG = {}
for i, r in con.execute("SELECT id, region FROM lieu WHERE rang = (SELECT MIN(rang) FROM lieu l2 WHERE l2.id = lieu.id)"):
    REG[i] = r
APP = {i: a for i, a in con.execute("SELECT id, apprentissage FROM formation")}
av = json.load(open(sys.argv[1]))
choix = ["R0 id (actuel)", "R1 places", "R2 mots de l'élève puis places"]
print("appel | n | lim | sans places dans l'ensemble | puis pour chaque règle : sans places montrées, régions, établissements, apprentissage, places médianes")
for c in av:
    if c["n"] <= 1 or c["limite"] <= 1: continue
    ids = c["ids"]; sp = sum(1 for i in ids if PLACES.get(i) is None)
    row = [f'{c["qid"]:9} n={c["n"]:<4} lim={c["limite"]:<3} sansplaces={sp:<4}']
    for nom in choix:
        m = REGLES[nom](ids, c["question"])[:c["limite"]]
        row.append(f'[{nom[:2]} sp={sum(PLACES.get(i) is None for i in m)} reg={len({REG.get(i) for i in m})} etab={len({INFO[i][2] for i in m})} app={sum(APP[i] for i in m)} med={statistics.median([PLACES.get(i) or 0 for i in m]):.0f}]')
    print(" ".join(row))
