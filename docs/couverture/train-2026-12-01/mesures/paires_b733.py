"""Les 3 paires de B733 dans une liste chercher_formations rangée par places (code du worktree courant, base en arg)."""
import json, os, sys, sqlite3, re
base = sys.argv[1]
sys.path.insert(0, os.getcwd()); sys.path.insert(0, os.path.join(os.getcwd(), "docs/couverture/b722/mesures"))
import banc; banc.BASE = base
o = banc.construire()
con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
PAIRES = (("psup:31236", "psup:31239"), ("psup:26203", "psup:31992"), ("psup:26106", "psup:31981"))
for a, b in PAIRES:
    ty, = con.execute("SELECT type FROM formation WHERE id=?", (a,)).fetchone()
    com, = con.execute("SELECT commune FROM lieu WHERE id=? ORDER BY rang LIMIT 1", (a,)).fetchone()
    args = ({"types": [ty]} if ty != "autre" else {"intitule_contient": "commerce"}) | {"communes": [com], "limite": 50}
    r, ids = banc.jouer(o, args, "")
    montres = list(r.ids)[:50]
    lignes = {l.split("]")[0].lstrip("- ["): l for l in r.texte.split("\n") if l.startswith("- [")}
    places = [int(m.group(1)) if (m := re.search(r"Places : (\d+) places", lignes.get(i, ""))) else None for i in montres]
    vus = [p for p in places if p is not None]
    decroit = all(x >= y for x, y in zip(vus, vus[1:])) and all(p is None for p in places[len(vus):])
    print(f"== {a} / {b} : {json.dumps(args, ensure_ascii=False)} -> {len(ids)} fiches, rangs {montres.index(a)+1 if a in montres else '-'} et {montres.index(b)+1 if b in montres else '-'}, places décroissantes : {decroit}")
    print("   en-tête :", next(l for l in r.texte.split("\n") if l.startswith("Ordre de la liste"))[:160])
    for i in (a, b):
        l = lignes.get(i, "(absente)")
        print(f"   {i} séparée={'(sur Parcoursup' in l and 'rien ici ne les distingue' not in l} : {l}")
