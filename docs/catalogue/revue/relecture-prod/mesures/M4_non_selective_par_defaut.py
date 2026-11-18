"""M4 : « formation non sélective » sur les fiches d'apprentissage ; part posée par défaut (fiche absente du jeu 2025) ;
ce que dit le catalogue 2026 (colonne `aut`) de ces mêmes fiches."""
import csv, json, sqlite3, sys
from collections import Counter
con = sqlite3.connect(f"file:{sys.argv[1]}?mode=ro", uri=True)
ids = json.load(open(sys.argv[2]))
cat = {}
with open(sys.argv[3], encoding="utf-8-sig") as fh:
    for li in csv.DictReader(fh, delimiter=";"):
        cat[li["gta"]] = li
neuves = {"psup_app:" + g for g in ids["ids_neuves"]["app"]}
np = {"psup_app:" + g for g in ids["ids_sans_chiffres_publies"]["app"]}
print("selectivite par espace :", con.execute("SELECT espace, selectivite, count(*) FROM formation GROUP BY 1,2 ORDER BY 1,2").fetchall())
rows = con.execute("SELECT id, type, selectivite FROM formation WHERE espace = 'psup_app'").fetchall()
ns = [r for r in rows if r[2] == "formation non sélective"]
print("psup_app non sélective :", len(ns), "; dont neuves/non publiées 2026 :", sum(r[0] in neuves for r in ns),
      "(dont non publiées :", sum(r[0] in np for r in ns), ")")
print("psup_app présentes en 2025 :", Counter(r[2] for r in rows if r[0] not in neuves))
print("psup_app neuves 2026 :", Counter(r[2] for r in rows if r[0] in neuves))
nsn = [r for r in ns if r[0] in neuves]
print("non sélective par défaut, par type :", dict(Counter(r[1] for r in nsn).most_common()))
aut = Counter()
for r in nsn:
    a = (cat.get(r[0].split(":")[1]) or {}).get("aut", None)
    aut["absente du catalogue" if a is None else ("épreuves de sélection" if "sélection" in a else (a or "(vide)"))] += 1
print("catalogue 2026, colonne aut, sur ces fiches :", dict(aut))
ex = [r for r in ns if r[0] not in neuves]
print("non sélective présentes en 2025 (valeur de la source) :", ex)
print("psup neuves 2026, sélectivité :", Counter(con.execute(f"SELECT selectivite FROM formation WHERE id = ?", ("psup:" + g,)).fetchone()[0]
                                              for g in ids["ids_neuves"]["psup"] if con.execute("SELECT 1 FROM formation WHERE id = ?", ("psup:" + g,)).fetchone()))
