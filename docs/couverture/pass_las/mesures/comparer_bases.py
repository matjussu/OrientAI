"""B-5 (CRITERE-pass-las.md) : écarts entre la base de prod et la base du lot, table par table, classés.

Chaque ligne d'une table est comparée par sa clé ; une différence est rangée dans une classe ATTENDUE (fiche PASS ou LAS,
une des 11 fiches de B31 et leurs noeuds, champs neufs, capacités et raisons de santé) ou HORS LISTE. Le critère : zéro
écart hors liste. Lecture seule des deux bases.

    python3 -I comparer_bases.py <base_prod.sqlite> <base_lot.sqlite> <b31_changements_attendus.json> > sortie.json
"""
import collections, json, sqlite3, sys

prod, lot, b31 = sys.argv[1:4]
A = sqlite3.connect(f"file:{prod}?mode=ro", uri=True)
B = sqlite3.connect(f"file:{lot}?mode=ro", uri=True)
ids_b31 = {x["id"] for x in json.load(open(b31, encoding="utf-8"))["attendus"]}
pass_las = {r[0] for r in A.execute("SELECT id FROM formation WHERE type IN ('pass','las')")}
CLES = {"formation": ("id",), "valeur": ("id", "champ", "session"), "champ": ("champ",), "source": ("source_id",),
        "noeud": ("noeud_id",), "lien": ("de", "vers", "nature"), "fait": ("fait_id",), "lieu": ("id", "rang"),
        "identifiant": ("noeud_id", "systeme", "valeur"), "indicateur": ("indicateur",), "regle": ("regle_id",)}


def lignes(con, table):
    cur = con.execute(f"SELECT * FROM {table}")
    cols = [d[0] for d in cur.description]
    out = {}
    for r in cur:
        d = dict(zip(cols, r))
        out[tuple(d[k] for k in CLES[table])] = d
    return out


def fiche_de(table, cle, d):
    for v in (d or {}).values():
        if isinstance(v, str) and (v in ids_b31 or v in pass_las):
            return v
    return None


def classe(table, cle, a, b):
    d = b or a
    f = fiche_de(table, cle, a) or fiche_de(table, cle, b)
    if table == "champ" and cle[0] in ("sante.filieres_candidatables", "sante.lien_places_mmopk"):
        return "champ neuf du lot"
    if table == "formation" and cle[0] in ids_b31:
        return "B31 : type"
    if f in ids_b31:
        return "B31 : rangement ou noeud de la fiche retypée"
    if table == "valeur" and f in pass_las:
        return "PASS/LAS : " + (d.get("champ") or "")
    if table == "fait" and (d.get("indicateur") or "").startswith("capacites_mmopk"):
        return "PASS/LAS : capacités (millésime, D4)"
    if table == "fait" and d.get("indicateur") == "sante.capacites_universite":
        return "PASS/LAS : capacités (millésime, D4)"
    if table == "lien" and f in pass_las:
        return "PASS/LAS : lien"
    if table == "noeud" and f in ids_b31:
        return "B31 : noeud"
    return "HORS LISTE"


res, exemples = {}, collections.defaultdict(list)
for table in CLES:
    la, lb = lignes(A, table), lignes(B, table)
    c = collections.Counter()
    for k in la.keys() | lb.keys():
        a, b = la.get(k), lb.get(k)
        if a == b:
            continue
        sorte = "ajout" if a is None else "retrait" if b is None else "modif"
        cl = classe(table, k, a, b)
        c[f"{cl} | {sorte}"] += 1
        if cl == "HORS LISTE" and len(exemples[table]) < 8:
            diff = {x: (a.get(x), b.get(x)) for x in (a or b) if a and b and a.get(x) != b.get(x)} if a and b else (a or b)
            exemples[table].append({"cle": list(map(str, k)), "sorte": sorte, "diff": {str(x): str(y)[:200] for x, y in diff.items()}})
    res[table] = dict(sorted(c.items()))
hors = sum(n for t in res.values() for k, n in t.items() if k.startswith("HORS LISTE"))
json.dump({"hors_liste": hors, "par_table": res, "exemples_hors_liste": exemples}, sys.stdout, ensure_ascii=False, indent=1)
