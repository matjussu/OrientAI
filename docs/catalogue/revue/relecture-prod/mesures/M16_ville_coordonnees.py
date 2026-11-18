"""M16 : commune affichée contredite par les coordonnées de la même fiche. Distance au centre de la commune (table commune).
Lecture seule. Compte les lieux de rang 1 (celui qu'affichent lire_fiche et les recherches) et tous les rangs."""
import math, sqlite3, sys
from collections import Counter
con = sqlite3.connect(f"file:{sys.argv[1]}?mode=ro", uri=True)
def km(a, b, c, d):
    p = math.pi / 180
    h = math.sin((c - a) * p / 2) ** 2 + math.cos(a * p) * math.cos(c * p) * math.sin((d - b) * p / 2) ** 2
    return 12742 * math.asin(math.sqrt(h))
typ = dict(con.execute("SELECT id, type FROM formation"))
rows = list(con.execute("SELECT l.id, l.rang, l.commune, l.code_insee, l.lat, l.lon, l.precision_geo, c.lat, c.lon, l.code_departement "
                        "FROM lieu l JOIN commune c ON c.code_insee = l.code_insee WHERE l.lat IS NOT NULL AND c.lat IS NOT NULL"))
print("lieux avec coordonnées et commune géolocalisée :", len(rows))
for seuil in (20, 30, 50, 100):
    s = [r for r in rows if km(r[4], r[5], r[7], r[8]) > seuil]
    s1 = {r[0] for r in s if r[1] == 1}
    hors_om = {r[0] for r in s if r[1] == 1 and not (r[9] or "").startswith("97")}
    print(f"  > {seuil} km : {len(s)} lieux ; fiches au lieu de rang 1 : {len(s1)} ; hors outre-mer : {len(hors_om)}",
          Counter(typ[i] for i in hors_om).most_common(8) if seuil == 30 else "")
s = sorted(((km(r[4], r[5], r[7], r[8]), r) for r in rows if r[1] == 1 and not (r[9] or '').startswith('97')), reverse=True)
for d, r in s[:12]: print(f"   {d:7.0f} km  {r[0]} {typ[r[0]]} affiché {r[2]} ({r[3]}), point {r[4]:.3f},{r[5]:.3f}, précision {r[6]}")
print("précision des lieux > 30 km hors outre-mer :", Counter(r[6] for d, r in s if d > 30))
