"""Lot 4 (ordre 2026-10-08-0820) : sorties à comparer avant et après, sur une base, avec le code d'un dossier donné
(avant : git archive de la branche après B15, sur la base relue B15). Lecture seule, aucun réseau, aucun modèle.

- outil `metiers` (v0.6) : questions de non-régression (maths, info hors lot, santé, B15) et témoins du lot 4 ;
- recherche filtrée par domaine (outil de recherche, `domaines`) : identifiants rendus pour info, maths, ingénieur ;
- bloc `domaines` de la route de lecture (src/api/domaines.py) pour toutes les formations.

    python3 -I rendus_lot4.py <racine_code> <base> <sortie.json>
"""
import json
import sqlite3
import sys

racine, base, sortie = sys.argv[1:4]
sys.path.insert(0, racine)
from src.api import domaines  # noqa: E402
from src.base_c import outils as bc  # noqa: E402
from src.v2 import metiers as mt  # noqa: E402

assert mt.__file__.startswith(racine), mt.__file__
con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
par_id = {fid: {"intitule": i} for fid, i in con.execute("SELECT id, intitule FROM formation")}
table = mt.table_noms(con)
# Liste fixée avant le code du lot 4 (critère 3 de CONCEPTION-lot-4.md) ; les témoins du lot sont marqués « lot4 ».
QUESTIONS = {
    "licence_mathematiques": ("mention", "licence Mathématiques"),
    "licence_informatique": ("mention", "licence Informatique"),
    "licence_miashs": ("mention", "licence Mathématiques et informatique appliquées aux sciences humaines et sociales"),
    "double_licence_maths_info": ("id", "psup:11477"),
    "master_informatique": ("mention", "master Informatique"),
    "master_actuariat": ("mention", "master Actuariat"),
    "ifsi": ("mention", "diplôme d'État d'infirmier"),
    "metier_actuaire": ("metier", "actuaire"),
    "metier_infirmier": ("metier", "infirmier/ère"),
    "metier_prof_maths": ("metier", "professeur/e de maths ou de physique-chimie"),
    "metier_prof_college_lycee": ("metier", "professeur/e de collège et de lycée"),
    "metier_enseignant_chercheur": ("metier", "enseignant/e-chercheur/euse"),
    "metier_cryptologue": ("metier", "cryptologue"),
    "lot4_metier_developpeur": ("metier", "développeur/euse informatique"),
    "lot4_metier_data_analyst": ("metier", "data analyst (analyste de données)"),
    "lot4_metier_hacker": ("metier", "hacker/euse (pirate informatique) éthique"),
    "lot4_but_la_rochelle": ("id", "psup:3053"),
    "lot4_but_sans_parcours": ("id", "psup:35520"),
    "lot4_but_sd_vcod": ("id", "psup:10137"),
    "lot4_bts_sio": ("id", "psup:10118"),
    "lot4_ciel_a": ("id", "psup:10053"),
    "lot4_ciel_b": ("id", "psup:10056"),
    "lot4_cs_sno": ("id", "psup:33625"),
}
out = {"code": mt.__file__, "metiers": {}}
for k, (quoi, v) in QUESTIONS.items():
    try:
        if quoi == "metier":
            t = mt.vers_parcours_v06(con, table, v, None)[0]
        else:
            t = mt.depuis_formation_v06(con, par_id, v if quoi == "id" else None, v if quoi == "mention" else None)[0]
    except Exception as e:                       # une erreur est une sortie à comparer, pas un arrêt
        t = f"ERREUR {type(e).__name__}: {e}"
    out["metiers"][k] = t
b = bc.Base.ouvrir(base)
out["recherche"] = {}
for d, types in (("info", None), ("maths", None), ("ingenieur", None), ("info", ["bts"])):
    r = bc.chercher_formations(b, domaines=[d], types=types, limite=50)       # 50 : plafond de l'outil
    out["recherche"][f"{d}|{','.join(types or [])}"] = {k: v for k, v in r.items() if k != "resultats"} | {
        "ids": [x["id"] for x in r["resultats"]]}
ids = [r[0] for r in con.execute("SELECT id FROM formation ORDER BY id")]
out["domaines"] = domaines.lire(con, ids)
json.dump(out, open(sortie, "w", encoding="utf-8"), ensure_ascii=False, indent=1, sort_keys=True)
print("ok", mt.__file__, {d: {k: v for k, v in r.items() if k != "ids"} for d, r in out["recherche"].items()})
