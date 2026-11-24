"""Sonde 0 USD : trois règles de sélection pour le bloc B589, sur les appels du banc et des témoins hors sujet."""
import json, sqlite3, sys
sys.path.insert(0, sys.argv[2])
from src.v2.connaissance import normaliser, termes_requete, _contient
con = sqlite3.connect(f"file:{sys.argv[1]}?mode=ro", uri=True)
val = dict(con.execute("SELECT id, valeur_texte FROM valeur WHERE champ='ecole_rncp_type'"))
def vc(t):
    t = (t or "").lower()
    return "au grade de licence" if "grade de licence" in t else "au grade de master" if "grade de master" in t else ("visé par l'État sans grade" if t.startswith("diplôme visé") else "")
ident, cle = {}, {}
for fid, a, b, c in con.execute("SELECT id, intitule, etablissement, type_libelle FROM formation WHERE id IN (SELECT id FROM valeur WHERE champ='ecole_cle')"):
    ident[fid] = normaliser(" ".join(x for x in (a, b, c) if x)); cle[fid] = (a, b)
for i, a in con.execute("SELECT noeud_id, attributs_json FROM noeud WHERE noeud_id LIKE 'concours:%'"):
    x = json.loads(a); ident[i] = normaliser(x["nom"] + " concours commun " + " ".join(e.get("ecole_programme") or "" for e in x["ecoles"])); cle[i] = (i, "")
complet = {k: v + " " + normaliser(vc(val.get(k))) for k, v in ident.items()}
def fts(docs):
    m = sqlite3.connect(":memory:"); m.execute("CREATE VIRTUAL TABLE d USING fts5(id UNINDEXED, t)")
    m.executemany("INSERT INTO d VALUES (?,?)", list(docs.items())); return m
F = {"ident": fts(ident), "complet": fts(complet)}
def run(q, choix, requis2, dedup):
    sel = ident if choix == "ident" else complet
    ts = [t for t in termes_requete(q) if sum(_contient(v, t) for v in sel.values()) <= 0.5 * len(sel)]
    if not ts: return ts, []
    req = min(2, len(ts)) if requis2 else 1
    ids = [r[0] for r in F[choix].execute("SELECT id FROM d WHERE d MATCH ? ORDER BY bm25(d), id", (" OR ".join(f'"{t}"*' for t in ts),))]
    ids = [i for i in ids if sum(_contient(sel[i], t) for t in ts) >= req]
    if dedup:
        vus, out = set(), []
        for i in ids:
            if cle[i] not in vus: vus.add(cle[i]); out.append(i)
        ids = out
    return ts, ids
Q = json.load(open(sys.argv[3]))
for nom, choix, r2 in (("V1 identite, 1 terme", "ident", False), ("V2 identite, 2 termes (regle du corpus)", "ident", True), ("V3 identite+valeur, 2 termes", "complet", True)):
    print(f"\n######## {nom}")
    for etiquette, q in Q:
        ts, ids = run(q, choix, r2, True)
        print(f"  [{etiquette}] {q[:70]!r}\n      discriminants={ts} -> {len(ids)} : " + " ; ".join(f"{i} {(cle[i][1] or '')[:22]}" for i in ids[:5]))
