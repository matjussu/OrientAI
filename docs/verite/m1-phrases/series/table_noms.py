"""Écrit `src/v2/bts_series_noms.json`, la table que lit `insertion_m1.phrases_bts` pour nommer les deux séries d'un BTS
(B860, ordre 2026-12-10-2040, textes validés par Matteo 16581 et 16582). Tirée de la mesure de #395, jamais tapée :
- `classes.json` (sortie de `classer.py`) : les fiches des classes « programme » (56) et « un_an_deux_ans » (4) ;
  « premiere_deuxieme_annee » et « non_etabli » restent hors table, donc numérotées comme aujourd'hui ;
- `groupes.json` (sortie de `groupes.py`, base servie 06178b961537) : les deux codes de formation de chaque fiche ;
- `remplacements.json` : le nouveau code est celui qui « remplace » l'autre (liste des diplômes professionnels) ;
- `mef_libelles.json` : 321110 « BTS en 1 an », 322210 « BTS en 2 ans : 2e année ».
Clé : id de fiche, puis code de formation ; valeur : nouveau, ancien, deux_ans ou un_an."""
import json
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
SORTIE = Path(sys.argv[1]) if len(sys.argv) > 1 else ICI.parents[3] / "src" / "v2" / "bts_series_noms.json"
classes = json.load(open(ICI / "classes.json"))["ids"]
groupes = {o["id"]: o for o in json.load(open(ICI / "groupes.json"))}
remplace = json.load(open(ICI / "remplacements.json"))["remplacements"]
mef6 = {r["mef_bcp_6"]: r["mef_bcp_6_lib_l"] for r in json.load(open(ICI / "mef_libelles.json"))["libelles"]}
assert "1 AN" in mef6["321110"] and "2 ANS : 2E" in mef6["322210"], mef6


def diplome(code):
    return code if len(code) == 8 else "320" + code[-5:]


table = {}
for i in classes["programme"]:
    codes = [s["code"] for s in groupes[i]["series"]]
    neufs = [c for c in codes if diplome(c) in remplace and remplace[diplome(c)]["ancien"] in map(diplome, codes)]
    assert len(neufs) == 1 and remplace[diplome(neufs[0])]["premiere_session"] == 2024, (i, codes)
    table[i] = {c: "nouveau" if c == neufs[0] else "ancien" for c in codes}
for i in classes["un_an_deux_ans"]:
    codes = [s["code"] for s in groupes[i]["series"]]
    table[i] = {c: {"321110": "un_an", "322210": "deux_ans"}[c[:6]] for c in codes}
    assert sorted(table[i].values()) == ["deux_ans", "un_an"], (i, codes)
assert len(table) == 60, len(table)
json.dump({"source": "docs/verite/m1-phrases/series/table_noms.py (mesure de #395, ordre 2026-12-10-2040)",
           "fiches": dict(sorted(table.items()))}, open(SORTIE, "w"), ensure_ascii=False, indent=1)
print(len(table), "fiches ->", SORTIE)
