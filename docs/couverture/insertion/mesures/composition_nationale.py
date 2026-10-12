"""De combien d'établissements est faite chaque ligne nationale InserSup (promo 2024) servie par le lot ?
Compte les lignes d'établissement (uo_lib != National) du même type et du même libellé dont la promotion contient 2024,
avec leurs sortants à 12 mois (même diffusés « nd » au taux, l'effectif est publié). Lecture seule.
    python3 -I composition_nationale.py <nationaux.json> <insersup.csv> > composition_nationale.json"""
import csv, json, re, sys, unicodedata
from collections import defaultdict
N, SUP = sys.argv[1:3]
def norme(t):
    s = unicodedata.normalize("NFKD", t or ""); s = "".join(ch for ch in s if not unicodedata.combining(ch)).upper()
    s = re.sub(r"\s+PARCOURS\s+.*$", "", s)
    return " ".join(re.findall(r"[A-Z0-9]+", s))
nat = json.load(open(N))
cles = {k for k, v in nat["lignes_nationales"].items() if v}
etab = defaultdict(list)
for r in csv.DictReader(open(SUP, encoding="utf-8-sig"), delimiter=";"):
    if r["uo_lib"] == "National" or "2024" not in r["promo"]: continue
    k = f"{r['type_diplome']}|{norme(r['libelle_diplome'])}"
    if k in cles:
        etab[k].append((r["uo_lib"], r["promo"], r["nb_sortants_12"], r["tx_sortants_en_emploi_sal_fr_12"]))
out = {}
for k in sorted(cles):
    L = etab.get(k, [])
    out[k] = {"national": nat["lignes_nationales"][k], "etablissements": len({x[0] for x in L}),
              "sortants_lignes_etab": sum(int(float(x[2])) for x in L if x[2] not in ("", "nd")),
              "lignes": sorted(L)}
json.dump(out, sys.stdout, ensure_ascii=False, indent=1)
