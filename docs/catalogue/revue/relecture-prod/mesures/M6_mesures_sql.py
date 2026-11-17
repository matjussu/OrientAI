"""M6 : étendues des sous-défauts de recherche, sur la base servie (lecture seule)."""
import sqlite3, sys, collections
from pathlib import Path
B = Path.home() / "projets/.orientia-bases-ref/train1_0cf2d76283bc.sqlite"
con = sqlite3.connect(f"file:{B}?mode=ro", uri=True)
q = lambda s, *a: con.execute(s, a).fetchall()
print("total fiches", q("SELECT count(*) FROM formation")[0][0])
# (a) œ / æ
lig = "(%s LIKE '%%œ%%' OR %s LIKE '%%æ%%' OR %s LIKE '%%Œ%%')"
c = lambda col: lig % (col, col, col)
print("a. fiches dont la commune (rang 1) porte œ/æ :", q(f"SELECT count(DISTINCT f.id) FROM formation f JOIN lieu l ON l.id=f.id AND l.rang=1 WHERE {c('l.commune')}")[0][0])
print("a. dont PASS/LAS :", q(f"SELECT f.type, count(DISTINCT f.id) FROM formation f JOIN lieu l ON l.id=f.id AND l.rang=1 WHERE {c('l.commune')} AND f.type IN ('pass','las') GROUP BY 1"))
print("a. PASS/LAS dont intitulé ou établissement porte œ/æ :", q(f"SELECT count(*) FROM formation f WHERE f.type IN ('pass','las') AND ({c('f.intitule')} OR {c('f.etablissement')})")[0][0])
print("a. communes œ/æ :", q(f"SELECT l.commune, count(DISTINCT l.id) FROM lieu l WHERE l.rang=1 AND {c('l.commune')} GROUP BY 1 ORDER BY 2 DESC"))
# (b) LAS homonymes d'une licence
las = q("SELECT id, intitule, etablissement FROM formation WHERE type='las'")
lic = collections.Counter((i, e) for i, e in q("SELECT intitule, etablissement FROM formation WHERE type='licence'"))
print("b. LAS :", len(las), "; homonymes exacts (intitulé+établissement) d'une licence :", sum(1 for _, i, e in las if lic[(i, e)]))
sans = [x for x in las if not any(k in x[1].lower() for k in ("santé", "sante", "las", "l.as", "l. as"))]
print("b. LAS sans santé/LAS/L.AS dans l'intitulé :", len(sans))
# (c) cs
cs = {r[0] for r in q("SELECT DISTINCT de FROM lien_lu WHERE nature='releve_de' AND vers LIKE 'dn:cs:%'")}
cs &= {r[0] for r in q("SELECT id FROM formation")}
nom_cs = {r[0] for r in q("SELECT id FROM formation WHERE intitule LIKE 'Certificat de Sp%'")}
print("c. type cs (calculé) :", len(cs), "; intitulé 'Certificat de Spécialisation...' :", len(nom_cs), "; hors type cs :", len(nom_cs - cs), "; type cs sans cet intitulé :", len(cs - nom_cs))
print("c. hors type cs, par début d'intitulé :", collections.Counter(("agricole" if "agricole" in i.lower() else "non agricole") for (i,) in q("SELECT intitule FROM formation WHERE id IN (%s)" % ",".join("?"*len(nom_cs-cs)), *sorted(nom_cs-cs))))
# (d) titre_pro
print("d. titre_pro :", q("SELECT count(*), sum(intitule LIKE '%Titre professionnel%') FROM formation WHERE type='titre_pro'"))
print("d. titre_pro sans 'Titre professionnel', 5 intitulés :", q("SELECT intitule FROM formation WHERE type='titre_pro' AND intitule NOT LIKE '%Titre professionnel%' LIMIT 5"))
# (e) bachelors en école d'ingénieurs
print("e. ecole_ingenieur par type_libelle :", q("SELECT type_libelle, count(*) FROM formation WHERE type='ecole_ingenieur' GROUP BY 1"))
print("e. intitulé exactement 'Formation Bac + 3' :", q("SELECT count(*) FROM formation WHERE type='ecole_ingenieur' AND trim(intitule) = 'Formation Bac + 3'"))
# (g) indiscernables : même intitulé, établissement, commune de rang 1
rows = q("SELECT f.id, f.type, f.espace, f.intitule, f.etablissement, l.commune FROM formation f LEFT JOIN lieu l ON l.id=f.id AND l.rang=1")
g = collections.defaultdict(list)
for fid, t, esp, i, e, com in rows:
    g[(i, e, com)].append((fid, t))
dbl = {k: v for k, v in g.items() if len(v) > 1}
print("g. groupes indiscernables (intitulé, établissement, commune) :", len(dbl), "; fiches :", sum(len(v) for v in dbl.values()))
par = collections.Counter(t for v in dbl.values() for _, t in v)
print("g. fiches par type :", par.most_common())
