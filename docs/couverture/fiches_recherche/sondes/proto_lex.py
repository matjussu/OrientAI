"""Sonde 0 USD : index lexical des fiches d'école et de concours (base servie), requêtes du banc du 24/11."""
import json, sqlite3, sys
sys.path.insert(0, ".")
from src.v2.connaissance import normaliser, termes_requete, _contient
base = sys.argv[1]
con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
docs = {}
for fid, intit, etab, tlib, dom in con.execute(
        "SELECT f.id, f.intitule, f.etablissement, f.type_libelle, f.domaine FROM formation f "
        "WHERE f.id IN (SELECT id FROM valeur WHERE champ='ecole_cle')"):
    docs[fid] = " ".join(x for x in (intit, etab, tlib) if x)
for i, a in con.execute("SELECT noeud_id, attributs_json FROM noeud WHERE noeud_id LIKE 'concours:%'"):
    x = json.loads(a)
    docs[i] = x["nom"] + " concours commun " + " ".join(e.get("ecole_programme", "") for e in x.get("ecoles", []))
print("docs", len(docs), "car. moyens", sum(map(len, docs.values())) // len(docs), "car. total", sum(map(len, docs.values())))
m = sqlite3.connect(":memory:")
m.execute("CREATE VIRTUAL TABLE d USING fts5(id UNINDEXED, t)")
m.executemany("INSERT INTO d VALUES (?,?)", [(k, normaliser(v)) for k, v in docs.items()])
norm = {k: normaliser(v) for k, v in docs.items()}
for q in sys.argv[2:]:
    ts = termes_requete(q)
    req = " OR ".join(f'"{t}"*' for t in ts)
    rows = [r[0] for r in m.execute("SELECT id FROM d WHERE d MATCH ? ORDER BY bm25(d), id", (req,))] if ts else []
    nb = {i: sum(_contient(norm[i], t) for t in ts) for i in rows}
    print(f"\n### {q}\n  termes={ts} candidats={len(rows)} >=2 termes: {sum(v>=2 for v in nb.values())}")
    for i in rows[:6]:
        print(f"  {nb[i]} {i} {docs[i][:110]}")

print("\n## frequence documentaire des termes (sur", len(docs), "fiches)")
vus = set()
for q in sys.argv[2:]:
    for t in termes_requete(q):
        if t not in vus:
            vus.add(t); print(f"  {t:14} {sum(_contient(norm[i], t) for i in docs)}")
