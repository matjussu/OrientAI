"""Différence, table par table, entre deux bases de l'étape C (lecture seule) : lignes présentes dans l'une seulement.
Usage : python docs/v2/mesures/diff_bases.py <base_avant> <base_apres>"""
import sqlite3
import sys

a = sqlite3.connect(f"file:{sys.argv[1]}?mode=ro", uri=True)
b = sqlite3.connect(f"file:{sys.argv[2]}?mode=ro", uri=True)
tables = [r[0] for r in a.execute("SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name")]
for t in tables:
    ra = set(a.execute(f"SELECT * FROM {t}").fetchall())
    rb = set(b.execute(f"SELECT * FROM {t}").fetchall())
    if ra != rb:
        print(f"{t} : {len(ra - rb)} lignes seulement avant, {len(rb - ra)} seulement après")
        for r in sorted(ra - rb, key=str)[:3]:
            print("   - avant :", str(r)[:220])
        for r in sorted(rb - ra, key=str)[:3]:
            print("   + après :", str(r)[:220])
print("tables comparées :", len(tables))
