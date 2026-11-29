"""B733 : ce qui change entre la base servie et la base neuve, table par table (lecture seule).

    python docs/couverture/b733/comparer_bases.py <base_avant> <base_apres>

Pour chaque table des deux bases : colonnes ajoutées ou retirées, puis lignes présentes d'un seul côté sur les colonnes
communes (`EXCEPT` dans SQLite, sur disque : rien n'est chargé en mémoire Python). `docs/v2/mesures/diff_bases.py`
compare des lignes entières : deux colonnes ajoutées y rendraient toutes les fiches différentes. La table `meta`
(date, commande, comptes de construction) est comparée clé par clé. Sortie : un rapport lisible, et le code 0 seulement
si rien ne diffère hors des colonnes et des clés de `meta` attendues (`ATTENDU`).
"""
from __future__ import annotations

import json
import sqlite3
import sys

ATTENDU_COLONNES = {"formation": {"etablissement_parcoursup", "intitule_parcoursup"}}
# genere_le change à chaque construction ; comptes_construction gagne noms_parcoursup_poses ; le manifeste porte le
# chemin de sortie et les empreintes de ses entrées, dont le code.
ATTENDU_META = {"genere_le", "comptes_construction", "entrees", "sortie"}


def colonnes(con, schema: str, table: str) -> list[str]:
    return [r[1] for r in con.execute(f"PRAGMA {schema}.table_info({table})")]


def main(avant: str, apres: str) -> int:
    con = sqlite3.connect(f"file:{apres}?mode=ro", uri=True)
    con.execute(f"ATTACH DATABASE 'file:{avant}?mode=ro' AS av")
    tables = lambda s: {r[0] for r in con.execute(f"SELECT name FROM {s}.sqlite_master WHERE type = 'table'")}  # noqa
    ta, tb = tables("av"), tables("main")
    fautes = []
    print(f"tables : {len(ta)} avant, {len(tb)} après ; seulement avant {sorted(ta - tb)}, seulement après {sorted(tb - ta)}")
    if ta != tb:
        fautes.append("tables")
    vues = lambda s: sorted(r[0] for r in con.execute(f"SELECT sql FROM {s}.sqlite_master WHERE type = 'view'"))  # noqa
    print("vues identiques :", vues("av") == vues("main"))
    if vues("av") != vues("main"):
        fautes.append("vues")
    for t in sorted(ta & tb):
        if t == "meta":
            continue
        ca, cb = colonnes(con, "av", t), colonnes(con, "main", t)
        ajout, retrait = set(cb) - set(ca), set(ca) - set(cb)
        communes = ", ".join(c for c in ca if c in cb)
        n_av = con.execute(f"SELECT count(*) FROM av.{t}").fetchone()[0]
        n_ap = con.execute(f"SELECT count(*) FROM main.{t}").fetchone()[0]
        seul_av = con.execute(f"SELECT count(*) FROM (SELECT {communes} FROM av.{t} EXCEPT SELECT {communes} FROM main.{t})").fetchone()[0]
        seul_ap = con.execute(f"SELECT count(*) FROM (SELECT {communes} FROM main.{t} EXCEPT SELECT {communes} FROM av.{t})").fetchone()[0]
        ligne = f"{t} : {n_av} -> {n_ap} lignes ; seulement avant {seul_av}, seulement après {seul_ap}"
        if ajout or retrait:
            ligne += f" ; colonnes ajoutées {sorted(ajout)}, retirées {sorted(retrait)}"
        print(ligne)
        if seul_av or seul_ap or n_av != n_ap or retrait or ajout - ATTENDU_COLONNES.get(t, set()):
            fautes.append(t)
        for c in sorted(ajout):
            remplies = con.execute(f"SELECT count(*) FROM main.{t} WHERE {c} IS NOT NULL").fetchone()[0]
            par_espace = dict(con.execute(f"SELECT espace, count(*) FROM main.{t} WHERE {c} IS NOT NULL GROUP BY 1")
                              .fetchall()) if "espace" in cb else {}
            print(f"   {c} : {remplies} lignes remplies {par_espace}")
    ma = {k: json.loads(v) for k, v in con.execute("SELECT cle, valeur FROM av.meta")}
    mb = {k: json.loads(v) for k, v in con.execute("SELECT cle, valeur FROM main.meta")}
    differe = sorted(k for k in set(ma) | set(mb) if ma.get(k) != mb.get(k))
    print("meta : clés qui diffèrent", differe)
    ca, cb = ma.get("comptes_construction", {}), mb.get("comptes_construction", {})
    print("   comptes_construction qui diffèrent :", {k: (ca.get(k), cb.get(k)) for k in sorted(set(ca) | set(cb))
                                                     if ca.get(k) != cb.get(k)})
    ea, eb = ma.get("entrees", {}), mb.get("entrees", {})
    print("   entrees qui diffèrent :", sorted(k for k in set(ea) | set(eb) if ea.get(k) != eb.get(k)))
    if set(differe) - ATTENDU_META:
        fautes.append("meta")
    print("RÉSULTAT :", "rien d'autre que l'attendu" if not fautes else f"écarts hors de l'attendu : {fautes}")
    return 1 if fautes else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
