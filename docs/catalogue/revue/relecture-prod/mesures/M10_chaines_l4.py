"""M10 : fiches servies qui reçoivent une chaîne du lot L4 (src/v2/chaines_l4.py, PAR_TYPE), et leur composition."""
import sqlite3, sys, collections
B = sys.argv[1]
con = sqlite3.connect(f"file:{B}?mode=ro", uri=True)
q = lambda s, *a: con.execute(s, a).fetchall()
for t in ("efts", "dn_made", "dna", "ecole_art", "iep"):
    print(t, q("SELECT count(*) FROM formation WHERE type = ?", t)[0][0])
print("droit (licence/las filiere Droit) :", q("SELECT count(*) FROM formation WHERE type IN ('licence','las') AND lower(trim(filiere)) = 'droit'")[0][0])
print("\n== ecole_art : établissement, statut, intitulé")
for r in q("SELECT etablissement, statut, count(*), min(intitule) FROM formation WHERE type='ecole_art' GROUP BY 1,2 ORDER BY 3 DESC"):
    print(" ", r)
print("\n== dna : statut")
print(q("SELECT statut, count(*) FROM formation WHERE type='dna' GROUP BY 1"))
print("\n== dn_made : statut")
print(q("SELECT statut, count(*) FROM formation WHERE type='dn_made' GROUP BY 1"))
print("\n== iep : établissement")
for r in q("SELECT etablissement, count(*) FROM formation WHERE type='iep' GROUP BY 1 ORDER BY 2 DESC"):
    print(" ", r)
print("\n== efts : diplôme par intitulé")
c = collections.Counter()
for (i,) in q("SELECT intitule FROM formation WHERE type='efts'"):
    il = i.lower()
    k = ("assistant de service social" if "service social" in il else "éducateur spécialisé" if "ducateur sp" in il
         else "éducateur de jeunes enfants" if "jeunes enfants" in il else "éducateur technique" if "technique sp" in il
         else "économie sociale familiale" if "conomie sociale" in il else "autre : " + i[:60])
    c[k] += 1
for k, v in c.most_common(): print(" ", v, k)
