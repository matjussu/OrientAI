import json, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from regles import REGLES, PLACES, INFO, SOEUR
from jeu import CIBLES
import sqlite3
av = json.load(open(sys.argv[1]))
con = sqlite3.connect("file:/home/matteo_linux/projets/clairiere/moteur/data/processed/base_etape_c.sqlite?mode=ro", uri=True); con.row_factory = sqlite3.Row
def fiche(i): return dict(con.execute("SELECT * FROM formation WHERE id=?", (i,)).fetchone())
def lieux(i): return [dict(r) for r in con.execute("SELECT * FROM lieu WHERE id=? ORDER BY rang", (i,))]
cible_ok = {}
lignes = []
for nom, f in REGLES.items():
    vis, tot, detail = 0, 0, []
    for c in av:
        if c["n"] <= 1: continue
        ordre = f(c["ids"], c["question"])
        crit = CIBLES.get(c["qid"])
        if crit:
            rangs = [k + 1 for k, i in enumerate(ordre) if crit[1](fiche(i), lieux(i))]
            tot += 1
            ok = bool(rangs) and rangs[0] <= c["limite"]
            vis += ok
            detail.append(f'{c["qid"]}:{rangs[0] if rangs else "-"}/{c["limite"]}')
    print(f"{nom:40} cible visible {vis}/{tot}   " + " ".join(detail))
