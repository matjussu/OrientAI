import csv, json, sqlite3, sys
old, new, avant_csv = sys.argv[1:4]
a = sqlite3.connect(f"file:{old}?mode=ro", uri=True); b = sqlite3.connect(f"file:{new}?mode=ro", uri=True)
cols = [r[1] for r in a.execute("PRAGMA table_info(lien)")]
ra = set(a.execute("SELECT * FROM lien")); rb = set(b.execute("SELECT * FROM lien"))
ia, ib = cols.index("de"), cols.index("vers"); ist = cols.index("statut")
seul_a = {(r[ia], r[ib]): r for r in ra - rb}; seul_b = {(r[ia], r[ib]): r for r in rb - ra}
NOTE = "appliquée aux BUT et au DCG, 13393"
cles = {(x["mention_noeud"], x["metier"]) for x in csv.DictReader(open(avant_csv, encoding="utf-8"), delimiter=";")
        if x["mention_noeud"].startswith("dn:but:") and NOTE in x["note"]}
print("cles csv", len(cles), "| seul avant", len(seul_a), "| seul apres", len(seul_b))
print("memes cles des deux cotes et = csv :", set(seul_a) == set(seul_b) == cles)
autres = {cols[i] for k in cles for i in range(len(cols)) if seul_a[k][i] != seul_b[k][i]}
print("colonnes qui changent :", autres, "| statuts", {(seul_a[k][ist], seul_b[k][ist]) for k in cles})
print("mentions :", sorted({k[0].split(" PARCOURS")[0] for k in cles}))
ma = dict(a.execute("SELECT * FROM meta")); mb = dict(b.execute("SELECT * FROM meta"))
print("cles meta qui changent :", [k for k in ma if ma[k] != mb.get(k)], set(mb) - set(ma))
ea, eb = json.loads(ma["entrees"]), json.loads(mb["entrees"])
def plat(d, p=""):
    return {f"{p}{k}": v for kk, vv in d.items() for k, v in (plat(vv, kk + ".").items() if isinstance(vv, dict) else [(kk, vv)])} if isinstance(d, dict) else {}
fa, fb = plat(ea), plat(eb)
print("entrees qui changent :", {k: (str(fa.get(k))[:12], str(fb.get(k))[:12]) for k in set(fa) | set(fb) if fa.get(k) != fb.get(k)})
print("metier_lu :", a.execute("SELECT count(*) FROM metier_lu").fetchone()[0], "->", b.execute("SELECT count(*) FROM metier_lu").fetchone()[0])
