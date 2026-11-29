import json, sys, os, sqlite3
sys.path.insert(0, os.path.dirname(__file__))
from banc import construire, jouer, BASE
from jeu import cas, CIBLES
o = construire()
con = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True); con.row_factory = sqlite3.Row
def fiche(i): return dict(con.execute("SELECT * FROM formation WHERE id=?", (i,)).fetchone())
def lieux(i): return [dict(r) for r in con.execute("SELECT * FROM lieu WHERE id=? ORDER BY rang", (i,))]
res = []
for c in cas():
    r, ids = jouer(o, c["args"], c["question"])
    lim = c["args"].get("limite", 20)
    crit = CIBLES.get(c["qid"])
    rangs = [k + 1 for k, i in enumerate(ids) if crit and crit[1](fiche(i), lieux(i))] if crit else None
    res.append({**c, "n": len(ids), "limite": lim, "ids": ids, "montres": list(r.ids)[:lim], "rangs_cibles": rangs})
    print(f'{c["qid"]:9} n={len(ids):<4} lim={lim:<3} cibles={(rangs or [])[:6] if crit else "-"} {"(aucune dans la liste)" if crit and not rangs else ""} {json.dumps(c["args"], ensure_ascii=False)[:90]}')
json.dump(res, open(sys.argv[1], "w"), ensure_ascii=False)
