"""Lignes neuves (absentes de la prod) des vues exposées et des statuts hors lien. Usage : audit_vues.py <prod> <nouvelle>"""
import sqlite3, sys
from collections import Counter
o = lambda b: sqlite3.connect(f"file:{b}?mode=ro", uri=True)
P, N = o(sys.argv[1]), o(sys.argv[2])
def rows(con, q): return set(map(tuple, con.execute(q)))
for v in ("lien_lu", "metier_lu", "etape_lue", "insertion_lue", "rangement_lu", "fait_expose", "fait_metier_lu", "valeur_lue"):
    cols = [r[1] for r in N.execute(f"PRAGMA table_info('{v}')")]
    pc = [r[1] for r in P.execute(f"PRAGMA table_info('{v}')")]
    if cols != pc:
        print(f"{v} : colonnes différentes {set(cols) ^ set(pc)}")
    q = f"SELECT * FROM {v}"
    a, b = rows(P, q), rows(N, q)
    neuf, parti = b - a, a - b
    print(f"\n{v} : prod {len(a)}, nouvelle {len(b)}, +{len(neuf)} -{len(parti)}")
    if "regle_id" in cols:
        i = cols.index("regle_id")
        for k, n in sorted(Counter(r[i] for r in neuf).items()): print(f"   + {n:5d} {k}")
        for k, n in sorted(Counter(r[i] for r in parti).items()): print(f"   - {n:5d} {k}")
    else:
        for r in sorted(neuf)[:3]: print("   +", r[:6])
        for r in sorted(parti)[:3]: print("   -", r[:6])
for t, q in (("compatibilite_domaine", "SELECT * FROM compatibilite_domaine"),
             ("noeuds au statut valide", "SELECT noeud_id, json_extract(attributs_json,'$.statut') FROM noeud WHERE json_extract(attributs_json,'$.statut') IS NOT NULL"),
             ("valeur.statut", "SELECT id, champ, statut FROM valeur")):
    a, b = rows(P, q), rows(N, q)
    print(f"\n{t} : +{len(b - a)} -{len(a - b)}", sorted(b - a)[:3], sorted(a - b)[:3])
