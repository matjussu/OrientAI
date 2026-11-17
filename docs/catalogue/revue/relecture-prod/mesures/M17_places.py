"""M17 / G3-05, G3-13 : places MMOPK des universités du panel (src/collect/sante_universites.py, recopiées des documents)
- LAS servi = somme de lignes publiées (somme_de) ?
- total publié contre PASS + LAS + passerelles (ce que l'écran affiche) : écart et part expliquée par « autres »
- fiches PASS/LAS servies rattachées à chaque université (fait_expose capacites_mmopk_*)."""
import sqlite3, sys
sys.path.insert(0, ".")
from src.collect import sante_universites as su
B = sys.argv[1]
con = sqlite3.connect(f"file:{B}?mode=ro", uri=True)
caps = [x.capacites for x in su.RECHERCHES.values() if x.capacites]
n_somme = n_ecart = 0
univ_somme, univ_ecart = set(), set()
for c in caps:
    for fil, d in c.par_filiere.items():
        somme = (d.get("somme_de") or {}).get("LAS")
        aff = sum(d.get(k) or 0 for k in ("PASS", "LAS", "passerelles"))
        tot = d.get("total")
        autres = d.get("autres")
        if somme:
            n_somme += 1; univ_somme.add(c.universite)
        if tot is not None and aff != tot:
            n_ecart += 1; univ_ecart.add(c.universite)
        print(f"{c.universite[:32]:32} {c.rentree[:12]:12} {fil:15} PASS={d.get('PASS')} LAS={d.get('LAS')}"
              f"{' (somme ' + '+'.join(somme) + ')' if somme else ''} pass.={d.get('passerelles')} total={tot}"
              f" affiché_somme={aff} écart={None if tot is None else tot - aff} autres={autres}")
print(f"\n{len(caps)} universités ; filières avec LAS = somme de lignes : {n_somme} ({len(univ_somme)} universités) ;"
      f" filières dont le total ne vaut pas PASS+LAS+passerelles : {n_ecart} ({len(univ_ecart)} universités)")
# fiches servies qui affichent des places MMOPK
q = con.execute("SELECT f.type, count(DISTINCT e.id) FROM fait_expose e JOIN formation f ON f.id = e.id "
                "WHERE e.indicateur LIKE 'capacites_mmopk_%' GROUP BY 1").fetchall()
print("fiches servies avec places MMOPK :", q)
univ_las = {c.universite for c in caps if any((d.get("somme_de") or {}).get("LAS") for d in c.par_filiere.values())}
print("universités dont la LAS servie est une somme :", sorted(univ_las))
