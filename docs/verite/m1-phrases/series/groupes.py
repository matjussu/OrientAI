"""Les fiches de BTS à deux séries de même libellé (périmètre « Première / Deuxième des deux séries »), avec les codes de
formation de chaque série. Ordre 2026-12-10-2010. Lecture seule de la base servie (data/processed/base_etape_c.sqlite)."""
import collections
import json
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from src.v2 import insertion_m1 as m  # noqa: E402

con = sqlite3.connect("file:data/processed/base_etape_c.sqlite?mode=ro", uri=True)
con.row_factory = sqlite3.Row
out = []
for (i,) in con.execute("SELECT DISTINCT id FROM insertion_lue WHERE dispositif = 'InserJeunes' ORDER BY id"):
    b = m.bts_de(con, i)
    groupes = collections.defaultdict(list)
    for lg, p in b:
        groupes[lg["diplome"]].append((lg, p))
    for g in groupes.values():
        if len(g) < 2:
            continue
        intitule = con.execute("SELECT intitule FROM formation WHERE id = ?", (i,)).fetchone()[0]
        out.append({"id": i, "intitule": intitule, "regime": g[0][0]["regime"], "etablissement": g[0][0]["etablissement"],
                    "diplome": g[0][0]["diplome"],
                    "series": [{"code": (json.loads(lg["perimetre_json"]).get("code_formation_mefstat11")
                                         or json.loads(lg["perimetre_json"]).get("code_formation_apprentissage")),
                                "taux_emploi_12m": lg["taux_emploi_12m"], "taux_poursuite_etudes": lg["taux_poursuite_etudes"],
                                "perimetre": p["perimetre"]} for lg, p in g]})
json.dump(out, open(Path(__file__).with_name("groupes.json"), "w"), ensure_ascii=False, indent=1)
print(len(out), "groupes ;", collections.Counter(o["regime"] for o in out))
print(collections.Counter(tuple(s["code"] for s in o["series"]) for o in out).most_common(40))
