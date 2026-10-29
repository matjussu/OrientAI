"""Diff complet table par table entre deux bases de l'étape C (lecture seule des deux).

Compare chaque table commune en entier, ligne contre ligne (EXCEPT dans les deux sens), sans clé ni échantillon :
une ligne qui change compte une fois « seulement avant » et une fois « seulement après ». La table `meta` est
comptée à part (elle porte les empreintes et la date, elle change à chaque construction).

    python3 -I diff_tables.py <avant.sqlite> <apres.sqlite> [--montrer N]

Sortie : une ligne par table qui diffère, puis les N premières lignes de chaque côté. Code de sortie 0 dans tous les
cas : le critère (quelles tables ont le droit de changer) se lit dans la sortie, il n'est pas codé ici.
Témoin positif (B284, 29/10) : contre la même base avec la table des champs modifiée, la table `champ` doit sortir.

Pourquoi pas `docs/v2/mesures/diff_bases.py` : il charge chaque table en entier dans un ensemble Python (la table
`valeur` de la base P2 a 1 164 627 lignes, une fois par base) et ne voit pas une table présente après seulement. Le
29/10, après un crash d'Ubuntu survenu avec ~1 Go de mémoire libre, le calcul reste dans SQLite.
"""
import sqlite3
import sys

args = sys.argv[1:]
montrer = 3
if "--montrer" in args:
    i = args.index("--montrer")
    montrer = int(args[i + 1])
    del args[i:i + 2]
avant, apres = args
con = sqlite3.connect(f"file:{avant}?mode=ro", uri=True)
con.execute("ATTACH DATABASE ? AS b", (f"file:{apres}?mode=ro",))


def tables(schema: str) -> set[str]:
    return {r[0] for r in con.execute(f"SELECT name FROM {schema}.sqlite_master WHERE type = 'table'")}


ta, tb = tables("main"), tables("b")
print(f"avant : {avant}\naprès : {apres}")
for t in sorted(ta ^ tb):
    print(f"{t} : présente {'avant' if t in ta else 'après'} seulement")
differe = 0
for t in sorted(ta & tb):
    seul_a = con.execute(f'SELECT * FROM main."{t}" EXCEPT SELECT * FROM b."{t}"').fetchall()
    seul_b = con.execute(f'SELECT * FROM b."{t}" EXCEPT SELECT * FROM main."{t}"').fetchall()
    n_a = con.execute(f'SELECT count(*) FROM main."{t}"').fetchone()[0]
    n_b = con.execute(f'SELECT count(*) FROM b."{t}"').fetchone()[0]
    if not seul_a and not seul_b and n_a == n_b:
        continue
    differe += 1
    print(f"{t}{' (meta : change à chaque construction)' if t == 'meta' else ''} : {len(seul_a)} lignes seulement "
          f"avant, {len(seul_b)} seulement après (comptes {n_a} -> {n_b})")
    if t == "meta":
        print("   clés :", sorted({r[0] for r in seul_a} | {r[0] for r in seul_b}))
        continue
    for r in seul_a[:montrer]:
        print("   - avant :", str(r)[:300])
    for r in seul_b[:montrer]:
        print("   + après :", str(r)[:300])
print(f"{len(ta & tb)} tables communes, {differe} différentes (meta comprise)")
