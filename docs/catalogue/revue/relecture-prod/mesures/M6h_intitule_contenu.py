"""M6h (G4-12) : fiches qu'une recherche par leur intitulé exact et leur commune ne met pas en tête parce qu'une AUTRE
fiche de la même commune, à l'intitulé différent qui contient tous les mots du premier, a le même score (1.0) et passe
devant au départage par id (src/v2/outils.py:2278). Calcul sur les mots normalisés (normaliser de src/v2/outils.py),
sans les mots de l'établissement et de la commune, que la requête ne contient pas (approximation : la botte de
trouver_formation contient aussi établissement, filière, spécialité, type et commune, ce qui ne peut qu'ajouter des
égalités)."""
import sys, sqlite3, collections
from pathlib import Path
sys.path.insert(0, ".")
from src.v2.outils import normaliser
B = Path.home() / "projets/.orientia-bases-ref/train1_0cf2d76283bc.sqlite"
con = sqlite3.connect(f"file:{B}?mode=ro", uri=True)
par_commune = collections.defaultdict(list)
for fid, intit, insee in con.execute("SELECT f.id, f.intitule, l.code_insee FROM formation f JOIN lieu l ON l.id=f.id AND l.rang=1"):
    par_commune[insee].append((fid, intit, frozenset(normaliser(intit).split())))
touchees = []
for insee, fs in par_commune.items():
    for a, ia, ma in fs:
        for b, ib, mb in fs:
            if b < a and normaliser(ib) != normaliser(ia) and ma < mb:
                touchees.append((a, ia, b, ib)); break
print("fiches dépassées par une fiche voisine dont l'intitulé contient le leur :", len(touchees))
print("par type :", collections.Counter(con.execute("SELECT type FROM formation WHERE id=?", (a,)).fetchone()[0] for a, *_ in touchees).most_common(8))
for t in touchees[:6]:
    print("  ", t[0], t[1][:50], "<-", t[2], t[3][:60])
