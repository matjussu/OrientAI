"""Fiches de prépa de la base servie, par voie et par famille de voies (ordre 2026-11-18-2030). Lecture seule.

La chaîne relue aujourd'hui (src/v2/prepas.py) couvre MPSI et MP2I ; le reste reçoit « pas encore le détail ».

    python3 -I comptes_base.py <base.sqlite> <sortie.json>
"""
import hashlib, json, sqlite3, sys
from pathlib import Path

base, sortie = sys.argv[1:3]
con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
par = dict(con.execute("SELECT filiere, COUNT(*) FROM formation WHERE type = 'cpge' GROUP BY filiere"))
FAMILLE = {"MPSI": "chaîne relue", "MP2I": "chaîne relue",
           "PCSI": "scientifique non relue", "PTSI": "scientifique non relue", "BCPST": "scientifique non relue",
           "TSI": "scientifique non relue", "TB": "scientifique non relue", "TPC": "scientifique non relue",
           "ECT - Option technologique": "économique", "ENS Rennes D1": "économique", "ENS Cachan D2": "économique",
           "Lettres": "littéraire", "B/L - Lettres et sciences sociales": "littéraire",
           "Option lettres et sciences humaines (St Cyr)": "littéraire", "Ecole nationale des Chartes": "littéraire"}
fam = {}
for f, n in par.items():
    k = "économique" if f.startswith("ECG") else FAMILLE.get(f, f"NON CLASSÉE : {f}")
    fam[k] = fam.get(k, 0) + n
out = {"base_sha256_12": hashlib.sha256(Path(base).read_bytes()).hexdigest()[:12], "cpge_total": sum(par.values()),
       "par_filiere": dict(sorted(par.items(), key=lambda x: -x[1])), "par_famille": fam,
       "cupge": con.execute("SELECT COUNT(*) FROM formation WHERE type = 'cupge'").fetchone()[0],
       "ecole_ingenieur": dict(con.execute("SELECT filiere, COUNT(*) FROM formation WHERE type = 'ecole_ingenieur' GROUP BY filiere"))}
assert not any(k.startswith("NON CLASSÉE") for k in fam), fam
json.dump(out, open(sortie, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1))
