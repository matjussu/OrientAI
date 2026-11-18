"""M10 / G1-11 : fiches CPGE par branche de src/v2/prepas.py:chaine (fiche lue par suites/metiers)."""
import sqlite3, sys, json
sys.path.insert(0, ".")
B = sys.argv[1]
con = sqlite3.connect(f"file:{B}?mode=ro", uri=True)
voies = json.load(open("src/v2/prepas_chaine.json"))["arrete"]["voies"]
print("voies relues (arrete.voies) :", list(voies))
rows = con.execute("SELECT filiere, domaine_regle, count(*) FROM formation WHERE type='cpge' GROUP BY 1,2 ORDER BY 3 DESC").fetchall()
eco = lambda f: any((f or "").startswith(d) for d in ("ECG", "ECT", "ENS Rennes D1", "ENS Cachan D2"))
tot = {"relue (MPSI/MP2I)": 0, "generique scientifique (etoilees + banques)": 0, "eco": 0, "autre (non scientifique)": 0}
for fil, reg, n in rows:
    if fil in voies: k = "relue (MPSI/MP2I)"
    elif eco(fil): k = "eco"
    elif reg in ("M01", "I10"): k = "generique scientifique (etoilees + banques)"
    else: k = "autre (non scientifique)"
    tot[k] += n
    print(f"  {n:4} {fil!r} {reg} -> {k}")
print(tot)
