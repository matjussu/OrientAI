"""Différence table par table entre deux bases de l'étape C, en SQL (ATTACH + EXCEPT, temporaires sur disque via
SQLITE_TMPDIR) : la version de docs/v2/mesures/diff_bases.py charge les tables en mémoire (1,19 million de lignes de
`valeur` par base), trop pour 2 Go disponibles (relevé du 30/11).
Usage : python ecarts_base.py <base_avant> <base_apres>"""
import sqlite3
import sys

con = sqlite3.connect(f"file:{sys.argv[1]}?mode=ro", uri=True)
con.execute(f"ATTACH DATABASE 'file:{sys.argv[2]}?mode=ro' AS b")
tables = [r[0] for r in con.execute("SELECT name FROM main.sqlite_master WHERE type = 'table' ORDER BY name")]
tables_b = [r[0] for r in con.execute("SELECT name FROM b.sqlite_master WHERE type = 'table' ORDER BY name")]
if tables != tables_b:
    print("TABLES DIFFÉRENTES :", sorted(set(tables) ^ set(tables_b)))
for t in tables:
    if t not in tables_b:
        continue
    n_a = con.execute(f"SELECT COUNT(*) FROM (SELECT * FROM main.{t} EXCEPT SELECT * FROM b.{t})").fetchone()[0]
    n_b = con.execute(f"SELECT COUNT(*) FROM (SELECT * FROM b.{t} EXCEPT SELECT * FROM main.{t})").fetchone()[0]
    if n_a or n_b:
        print(f"{t} : {n_a} lignes seulement avant, {n_b} seulement après")
        for r in con.execute(f"SELECT * FROM main.{t} EXCEPT SELECT * FROM b.{t} LIMIT 40"):
            print("   - avant :", str(r)[:260])
        for r in con.execute(f"SELECT * FROM b.{t} EXCEPT SELECT * FROM main.{t} LIMIT 40"):
            print("   + après :", str(r)[:260])
print("tables comparées :", len(tables))
