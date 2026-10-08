"""Rendus de l'outil metiers (v0.6, B15) sur une base, avec le code d'un dossier donné (avant : git archive de main).
    python3 -I rendus.py <racine_code> <base> <sortie.json>"""
import json, sqlite3, sys
racine, base, sortie = sys.argv[1:4]
sys.path.insert(0, racine)
from src.v2 import metiers as mt
assert mt.__file__.startswith(racine), mt.__file__
con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
par_id = {fid: {"intitule": i} for fid, i in con.execute("SELECT id, intitule FROM formation")}
table = mt.table_noms(con)
questions = {
    "licence_informatique": ("mention", "licence Informatique"),
    "double_licence_maths_info": ("id", "psup:11477"),
    "licence_mathematiques": ("mention", "licence Mathématiques"),
    "licence_miashs": ("mention", "licence Mathématiques et informatique appliquées aux sciences humaines et sociales"),
    "metier_prof_college_lycee": ("metier", "professeur/e de collège et de lycée"),
    "metier_prof_maths": ("metier", "professeur/e de maths ou de physique-chimie"),
    "metier_enseignant_chercheur": ("metier", "enseignant/e-chercheur/euse"),
}
out = {"code": mt.__file__}
for k, (quoi, v) in questions.items():
    if quoi == "metier":
        t, _, _ = mt.vers_parcours_v06(con, table, v, None)
    else:
        t, _, _ = mt.depuis_formation_v06(con, par_id, v if quoi == "id" else None, v if quoi == "mention" else None)
    out[k] = t
json.dump(out, open(sortie, "w"), ensure_ascii=False, indent=1)
print("ok", mt.__file__)
