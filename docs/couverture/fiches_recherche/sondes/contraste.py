"""Sonde 0 USD : règle contrastive. Terme retenu pour SÉLECTIONNER si (a) dans au plus la moitié des fiches et
(b) sa part de fiches qui le contiennent dépasse sa part de sections du corpus de procédures qui le contiennent.
Classement : BM25 sur tous les termes qui passent (a). Fiches : identité + valeur ; dédoublonnage (intitulé, établissement)."""
import json, sqlite3, sys
sys.path.insert(0, sys.argv[2])
from src.v2.connaissance import normaliser, termes_requete, _contient
exec(open(sys.argv[4]).read().split("Q = json.load")[0].split("from src.v2.connaissance")[1].split("\n", 1)[1])  # docs, cle, complet, fts
sections = [json.loads(l) for l in open(sys.argv[2] + "/data/procedures/sections.jsonl", encoding="utf-8") if l.strip()]
corpus = [normaliser(s["titre"] + " " + s["texte"]) for s in sections]
def part(docs, t): return sum(_contient(v, t) for v in docs) / len(docs)
Q = json.load(open(sys.argv[3]))
for etiquette, q in Q:
    ts = termes_requete(q)
    a = [t for t in ts if part(list(complet.values()), t) <= 0.5]
    b = [t for t in a if part(list(complet.values()), t) > part(corpus, t)]
    detail = " ".join(f"{t}({part(list(complet.values()),t):.2f}/{part(corpus,t):.2f})" for t in a)
    ids = []
    if b:
        rows = [r[0] for r in F["complet"].execute("SELECT id FROM d WHERE d MATCH ? ORDER BY bm25(d), id", (" OR ".join(f'"{t}"*' for t in a),))]
        ids = [i for i in rows if any(_contient(complet[i], t) for t in b)]
        vus, out = set(), []
        for i in ids:
            if cle[i] not in vus: vus.add(cle[i]); out.append(i)
        ids = out
    print(f"[{etiquette}] {q[:60]!r}\n    (a) {detail}\n    selection={b} -> {len(ids)} : " + " ; ".join(f"{i} {(cle[i][1] or '')[:20]}" for i in ids[:5]))
