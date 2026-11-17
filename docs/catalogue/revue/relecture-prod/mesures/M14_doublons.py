"""M14 (G1-16, G2-13) : fiches dont metiers(id) atteint le même métier par plusieurs diplômes reliés (parcours), donc
le liste sous plusieurs enregistrements alors que le compte porte sur les noms distincts."""
import sqlite3, collections
from pathlib import Path
B = Path.home() / "projets/.orientia-bases-ref/train1_0cf2d76283bc.sqlite"
con = sqlite3.connect(f"file:{B}?mode=ro", uri=True)
rel = collections.defaultdict(set)
for de, vers in con.execute("SELECT de, vers FROM lien_lu WHERE nature='releve_de'"):
    rel[de].add(vers)
met = collections.defaultdict(set)
for de, m in con.execute("SELECT de, metier FROM metier_lu"):
    met[de].add(m)
fiches = [r[0] for r in con.execute("SELECT id FROM formation")]
touchees = 0; types = collections.Counter()
for f in fiches:
    c = collections.Counter(m for d in rel.get(f, ()) for m in met.get(d, ()))
    if any(v > 1 for v in c.values()):
        touchees += 1; types[f.split(":")[0]] += 1
print("fiches dont un métier est atteint par au moins deux diplômes reliés :", touchees, dict(types))
