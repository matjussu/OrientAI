"""M14 (G2-02) : fiches de licence dont metiers(id) passe par les masters compatibles et rend au moins un métier dont
le niveau d'accès Onisep est sous bac + 5, dit atteint « par le master » comme formation minimale."""
import sqlite3, re
from pathlib import Path
B = Path.home() / "projets/.orientia-bases-ref/train1_0cf2d76283bc.sqlite"
con = sqlite3.connect(f"file:{B}?mode=ro", uri=True)
niv = dict(con.execute("SELECT portee, valeur_texte FROM fait_metier_lu WHERE indicateur='niveau_acces_metier'"))
bas = lambda m: bool(niv.get(m)) and niv[m] != "bac + 5" and not re.match(r"bac \+ [6-9]", niv[m])
mm = {}
for de, m in con.execute("SELECT de, metier FROM metier_lu WHERE niveau='master'"):
    mm.setdefault(de, set()).add(m)
lic_bas = set()
for lic, master in con.execute("SELECT de, vers FROM lien_lu WHERE nature='compatible_reglementaire'"):
    if any(bas(m) for m in mm.get(master, ())):
        lic_bas.add(lic)
fiches = {r[0] for r in con.execute(f"SELECT DISTINCT de FROM lien_lu WHERE nature='releve_de' AND vers IN ({','.join('?'*len(lic_bas))})", sorted(lic_bas))}
fiches &= {r[0] for r in con.execute("SELECT id FROM formation")}
print("mentions de licence touchées :", len(lic_bas), "; fiches servies touchées :", len(fiches))
print("par type :", con.execute(f"SELECT type, count(*) FROM formation WHERE id IN ({','.join('?'*len(fiches))}) GROUP BY 1", sorted(fiches)).fetchall())
