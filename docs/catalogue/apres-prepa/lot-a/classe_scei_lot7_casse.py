"""Ajoute type_ligne (agregat_concours / ecole) au CSV SCEI et résume par filière.
Règle : une ligne est un agrégat si son libellé commence par 'Concours' ET au moins 2 autres lignes de la même
filière partagent son con_cod. Usage: python3 -I classe_scei.py in.csv out.csv"""
import csv, sys, collections
R=list(csv.DictReader(open(sys.argv[1])))
n=collections.Counter((r["filiere"],r["con_cod"]) for r in R)
def num(x):
    x=(x or "").replace("*","").replace(" ","").strip()
    return int(x) if x.isdigit() else None
for r in R:
    r["type_ligne"]="agregat_concours" if r["ecole_concours"].lower().startswith("concours") and n[(r["filiere"],r["con_cod"])]>=3 else "ecole"
    r["asterisque_places"]="1" if "*" in r["places"] else "0"
w=csv.DictWriter(open(sys.argv[2],"w",newline=""),fieldnames=list(R[0].keys())); w.writeheader(); w.writerows(R)
print("AGREGATS:"); [print("  ",r["filiere"],"|",r["ecole_concours"],"|",r["integres"]) for r in R if r["type_ligne"]=="agregat_concours"]
print("\nfiliere | lignes ecole | ecoles avec >=1 integre | somme integres (lignes ecole, hors agregats) | top 8")
for f in sorted({r["filiere"] for r in R}):
    E=[r for r in R if r["filiere"]==f and r["type_ligne"]=="ecole"]
    I=[(num(r["integres"]),r["ecole_concours"]) for r in E if num(r["integres"])]
    print(f, len(E), len(I), sum(i for i,_ in I), sorted(I,reverse=True)[:8])
