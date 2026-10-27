"""Attendu de la réécriture de la référence de dérive du lot L1 (ordre 2026-10-27-1200, go de Jarvis du 27/10 sur le modèle
de l'éco) : écrit et commité AVANT le geste `--ecrire-reference-derive`.

Attendu : toute ligne de la table `fait` de la base d'avant (v2p, 2389eda134b9, 9 245 faits) se retrouve à l'identique,
toutes colonnes, dans la base reconstruite ; aucune ne change ni ne disparaît ; seuls des faits neufs entrent. Un seul
fait d'avant changé ou absent : code 1, et l'on s'arrête (aucune correction au jugé).

    python docs/couverture/l1/verifier_faits_inchanges.py <base_avant.sqlite> <base_apres.sqlite>
"""
import sqlite3
import sys


def faits(chemin: str) -> dict:
    con = sqlite3.connect(f"file:{chemin}?mode=ro&immutable=1", uri=True)
    cols = [r[1] for r in con.execute("PRAGMA table_info(fait)")]
    return {r[0]: r for r in con.execute(f"SELECT {', '.join(cols)} FROM fait")}, cols


def main(avant: str, apres: str) -> int:
    a, cols = faits(avant)
    b, cols_b = faits(apres)
    if not a:
        print("base d'avant sans fait : la preuve porterait sur zéro fait")
        return 1
    if cols != cols_b:
        print(f"colonnes différentes : {cols} contre {cols_b}")
        return 1
    absents = [k for k in a if k not in b]
    changes = [k for k in a if k in b and a[k] != b[k]]
    print(f"faits avant {len(a)}, après {len(b)}, neufs {len(set(b) - set(a))}, absents {len(absents)}, "
          f"changés {len(changes)}")
    for k in (absents + changes)[:5]:
        print("  écart :", a[k], "->", b.get(k))
    return 1 if absents or changes else 0


if __name__ == "__main__":
    raise SystemExit(main(*sys.argv[1:3]))
