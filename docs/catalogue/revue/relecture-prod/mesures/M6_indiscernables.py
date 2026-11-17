"""M6 g : fiches indiscernables dans une ligne de liste (intitulé | établissement | commune), et ce qui resterait
indiscernable si la ligne portait aussi le type, la spécialité (option, voie, majeure) et le mode (apprentissage)."""
import sqlite3, collections
from pathlib import Path
B = Path.home() / "projets/.orientia-bases-ref/train1_0cf2d76283bc.sqlite"
con = sqlite3.connect(f"file:{B}?mode=ro", uri=True)
rows = con.execute("SELECT f.id, f.type, f.espace, f.intitule, f.etablissement, l.commune, f.specialite, f.type_libelle, "
                   "f.apprentissage, f.filiere FROM formation f LEFT JOIN lieu l ON l.id=f.id AND l.rang=1").fetchall()
def groupes(cle):
    g = collections.defaultdict(list)
    for r in rows:
        g[cle(r)].append(r)
    d = [v for v in g.values() if len(v) > 1]
    return len(d), sum(len(v) for v in d), collections.Counter(r[1] for v in d for r in v)
print("ligne actuelle (intitulé, étab, commune) :", groupes(lambda r: (r[3], r[4], r[5]))[:2])
print("+ type :", groupes(lambda r: (r[3], r[4], r[5], r[1]))[:2])
n, f, par = groupes(lambda r: (r[3], r[4], r[5], r[1], r[6], r[8]))
print("+ type + spécialité + apprentissage :", n, f, par.most_common())
n, f, par = groupes(lambda r: (r[3], r[4], r[5], r[1], r[6], r[8], r[9], r[0].split(':')[0]))
print("+ filière + espace :", n, f, par.most_common())
print("PASS : spécialité renseignée", con.execute("SELECT count(*), sum(specialite IS NOT NULL AND specialite<>'') FROM formation WHERE type='pass'").fetchall())
print("CPGE : spécialité renseignée", con.execute("SELECT count(*), sum(specialite IS NOT NULL AND specialite<>'') FROM formation WHERE type='cpge'").fetchall())
print("titre_pro dont l'intitulé commence par DEUST :", con.execute("SELECT count(*) FROM formation WHERE type='titre_pro' AND intitule LIKE 'DEUST%'").fetchall())
