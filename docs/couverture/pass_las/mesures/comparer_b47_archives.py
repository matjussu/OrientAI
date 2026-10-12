"""B47 : compare la lecture des effectifs de deux codes (sorties de b47_effectifs_archives.py), phrase par phrase,
hors du lot et dans le lot, avec le témoin positif (la citation verbatim du SIES, qui doit changer).

    python3 -I comparer_b47_archives.py <archives_avant.json> <archives_apres.json> > comparaison.json
"""
import json
import sys

a, b = (json.load(open(p, encoding="utf-8")) for p in sys.argv[1:3])
TEMOIN = "Le SIES le décrit ainsi : « Pour 100 bacheliers 2022 inscrits en PASS ou en LAS, 29 ont été admis en un an."
out = {"code_avant": a["code"], "code_apres": b["code"], "fichiers": a["fichiers"], "reponses": a["reponses"]}
for cle in ("hors_lot", "lot"):
    assert set(a[cle]) == set(b[cle])
    out[cle] = {"phrases": len(a[cle]), "avec_effectif_avant": sum(bool(v) for v in a[cle].values()),
                "changent": [{"phrase": p, "avant": a[cle][p], "apres": b[cle][p]} for p in sorted(a[cle])
                             if a[cle][p] != b[cle][p]]}
out["temoin"] = {"phrase": TEMOIN, "avant": a["lot"].get(TEMOIN), "apres": b["lot"].get(TEMOIN)}
assert out["temoin"]["avant"] == [2022.0] and out["temoin"]["apres"] == [], out["temoin"]
json.dump(out, sys.stdout, ensure_ascii=False, indent=1)
