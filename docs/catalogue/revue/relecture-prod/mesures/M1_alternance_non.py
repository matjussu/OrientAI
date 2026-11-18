"""M1 : fiches servies dont la vue détaillée affiche « Existe en alternance : non » (valeur alternance disponible à 0),
par espace et type ; sous-ensembles où le « non » est contredit par la base elle-même."""
import re, sqlite3, sys, unicodedata
from collections import Counter
B = sys.argv[1]
con = sqlite3.connect(f"file:{B}?mode=ro", uri=True)
non = con.execute("SELECT f.id, f.espace, f.type, f.intitule, f.etablissement, f.type_libelle FROM valeur v JOIN formation f ON f.id = v.id "
                  "WHERE v.champ = 'alternance' AND v.statut = 'disponible' AND v.valeur_num = 0").fetchall()
oui = con.execute("SELECT count(*) FROM valeur WHERE champ = 'alternance' AND statut = 'disponible' AND valeur_num = 1").fetchone()[0]
print("affichent non :", len(non), "; affichent oui :", oui)
print("par espace :", dict(Counter(e for _, e, *_ in non)))
c = Counter((e, t) for _, e, t, *_ in non)
print("par espace/type :")
for k, n in sorted(c.items(), key=lambda x: -x[1]):
    tot = con.execute("SELECT count(*) FROM formation WHERE espace = ? AND type = ?", k).fetchone()[0]
    print(f"  {k[0]:5} {k[1]:16} {n:6} sur {tot}")
lp = [x for x in non if x[5] == 'Licence professionnelle']
print("dont licences pro (type_libelle) :", len(lp))
# (a) Parcoursup : même intitulé « - en apprentissage » existe quelque part en base (borne basse, G7-03)
def n(t): return " ".join(unicodedata.normalize("NFKD", t or "").encode("ascii", "ignore").decode().lower().split())
app = {n(re.sub(r"\s*-\s*en apprentissage\s*$", "", i, flags=re.I)) for (i,) in con.execute("SELECT intitule FROM formation WHERE espace = 'psup_app'")}
psup_non = [x for x in non if x[1] == 'psup']
jum = [x for x in psup_non if n(x[3]) in app]
print("psup non avec intitulé identique en apprentissage ailleurs en base :", len(jum), dict(Counter(x[2] for x in jum).most_common(8)))
# (b) Parcoursup : texte de coût ou détail qui parle d'apprentissage/alternance sur la fiche même
cout = {r[0] for r in con.execute("SELECT DISTINCT id FROM valeur WHERE statut = 'disponible' AND (champ LIKE 'cout%' OR champ LIKE 'frais%') "
                                   "AND (lower(coalesce(valeur_texte,'')) LIKE '%apprenti%' OR lower(coalesce(valeur_texte,'')) LIKE '%alternance%' "
                                   "OR (champ = 'cout.gratuit_en_apprentissage' AND valeur_num = 1))")}
contr = [x for x in psup_non if x[0] in cout]
print("psup non avec coût qui parle d'apprentissage sur la même fiche :", len(contr), dict(Counter(x[2] for x in contr).most_common(10)))
# (c) MonMaster : jumelle même intitulé et même établissement marquée alternance = 1
mm1 = {(r[0], r[1]) for r in con.execute("SELECT f.intitule, f.etablissement FROM valeur v JOIN formation f ON f.id = v.id "
                                          "WHERE v.champ = 'alternance' AND v.valeur_num = 1 AND f.espace = 'mm'")}
mmj = [x for x in non if x[1] == 'mm' and (x[3], x[4]) in mm1]
print("mm non avec jumelle (intitulé, établissement) à oui :", len(mmj))
# (d) Parcoursup : définition affichée aux masters (première phrase seulement)
d = con.execute("SELECT definition FROM champ WHERE champ = 'alternance'").fetchone()[0]
print("définition en base :", d)
print("définition affichée (format_d._definition_courte) :", d.split(". ")[0])
