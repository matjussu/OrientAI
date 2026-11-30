"""Vérification croisée B722 x B733 : rejoue le jeu de B722 (mesures/jeu.py) avec le code du worktree courant sur la
base donnée en argument. Sortie : une ligne par appel, rang des cibles dans l'ordre complet et visibilité dans la liste
montrée (ids[:limite]). Lancé depuis la racine du worktree ; rien n'est écrit dans l'arbre."""
import json, os, sys, sqlite3, subprocess, hashlib
base, sortie = sys.argv[1], sys.argv[2]
sys.path.insert(0, os.getcwd()); sys.path.insert(0, os.path.join(os.getcwd(), "docs/couverture/b722/mesures"))
import banc
banc.BASE = base
from jeu import cas, CIBLES
o = banc.construire()
con = sqlite3.connect(f"file:{base}?mode=ro", uri=True); con.row_factory = sqlite3.Row
fiche = lambda i: dict(con.execute("SELECT * FROM formation WHERE id=?", (i,)).fetchone())
lieux = lambda i: [dict(r) for r in con.execute("SELECT * FROM lieu WHERE id=? ORDER BY rang", (i,))]
sha = hashlib.sha256(open(base, "rb").read()).hexdigest()[:12]
tete = subprocess.run(["git", "rev-parse", "--short=8", "HEAD"], capture_output=True, text=True).stdout.strip()
lignes = [f"base {sha}, tête {tete}"]; res = []
for c in cas():
    r, ids = banc.jouer(o, c["args"], c["question"])
    lim = c["args"].get("limite", 20); crit = CIBLES.get(c["qid"])
    rangs = [k + 1 for k, i in enumerate(ids) if crit[1](fiche(i), lieux(i))] if crit else None
    montres = list(r.ids)[:lim]
    vis = (any(crit[1](fiche(i), lieux(i)) for i in montres) if crit else None)
    res.append({"qid": c["qid"], "args": c["args"], "n": len(ids), "rangs": rangs, "visible": vis, "texte": r.texte})
    lignes.append(f'{c["qid"]:9} n={len(ids):<4} lim={lim:<3} cibles={(rangs or [])[:6] if crit else "-"} visible={vis} {json.dumps(c["args"], ensure_ascii=False)[:80]}')
print("\n".join(lignes)); json.dump(res, open(sortie, "w"), ensure_ascii=False)
