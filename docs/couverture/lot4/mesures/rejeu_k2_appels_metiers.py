"""Correctif 2 du rebanc du lot 4, critère K2 : tous les appels `metiers` des archives des rebancs du 07/10 soir et du
08/10, rejoués sur une base avec le code d'un dossier donné (sortie texte ou refus) ; la comparaison avant/après se fait
sur deux sorties de ce script.

    python3 -I rejeu_k2_appels_metiers.py <racine_code> <base.sqlite> <sortie.json>
"""
import glob
import json
import sqlite3
import sys

racine, base, sortie = sys.argv[1:4]
sys.path.insert(0, racine)
from src.base_c import outils as bc  # noqa: E402
from src.v2 import metiers as mt  # noqa: E402

assert mt.__file__.startswith(racine), mt.__file__
ICI = "/home/matteo_linux/projets/OrientIA-wt-metiers/results/demo"
con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
par_id = {i: {"intitule": t} for i, t in con.execute("SELECT id, intitule FROM formation")}
table = mt.table_noms(con)
appels = set()
for f in sorted(glob.glob(f"{ICI}/2026-10-07-couverture-rebanc/reponses_*.json")
                + glob.glob(f"{ICI}/2026-10-08-couverture-lot4-rebanc/reponses_*.json")):
    for c in json.load(open(f, encoding="utf-8"))["conversations"]:
        for t in c["tours"]:
            for o in t.get("outils") or []:
                a = o.get("arguments") or o.get("args")
                if isinstance(a, str):
                    try:
                        a = json.loads(a)
                    except ValueError:
                        continue
                if o.get("nom") == "metiers" and isinstance(a, dict):
                    appels.add(json.dumps({k: a.get(k) for k in ("id", "mention", "metier") if a.get(k)},
                                          ensure_ascii=False, sort_keys=True))
out = {}
for cle in sorted(appels):
    a = json.loads(cle)
    try:
        if a.get("metier"):
            out[cle] = mt.vers_parcours_v06(con, table, a["metier"], None)[0]
        else:
            out[cle] = mt.depuis_formation_v06(con, par_id, a.get("id"), a.get("mention"))[0]
    except bc.FiltreInvalide as e:
        out[cle] = f"REFUS : {e}"
json.dump({"code": mt.__file__, "appels": out}, open(sortie, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(out), "appels distincts", mt.__file__)
