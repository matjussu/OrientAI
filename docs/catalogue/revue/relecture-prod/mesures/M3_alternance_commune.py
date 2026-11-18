"""M3 (B467) : fiches dont « Existe en alternance : oui » repose en tout ou partie sur un rattachement par commune."""
import sqlite3, sys
from collections import Counter
con = sqlite3.connect(f"file:{sys.argv[1]}?mode=ro", uri=True)
print("liens par mode :", con.execute("SELECT rattachee_par, count(*), count(DISTINCT id) FROM alternance_lien GROUP BY 1").fetchall())
par = {}
for i, r in con.execute("SELECT id, rattachee_par FROM alternance_lien"):
    par.setdefault(i, set()).add(r)
seul = [i for i, s in par.items() if s == {"commune"}]
mixte = [i for i, s in par.items() if s == {"commune", "uai"}]
t = dict(con.execute("SELECT id, type FROM formation"))
print("fiches à oui par commune SEULEMENT :", len(seul), dict(Counter(t[i] for i in seul).most_common()))
print("fiches à oui avec liens uai ET commune (liste mêlée) :", len(mixte))
oui = {r[0] for r in con.execute("SELECT id FROM valeur WHERE champ = 'alternance' AND valeur_num = 1")}
print("contrôle : fiches psup à oui :", len({i for i in oui if i.startswith('psup:')}), "; fiches avec au moins un lien :", len(par),
      "; oui sans lien :", len({i for i in oui if i.startswith('psup:')} - set(par)))
