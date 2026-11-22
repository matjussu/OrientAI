"""D'où vient l'écart entre le « 608 » de la carte v0 et mes 334 / 619 ? (B564, ordre 2026-11-18-2030)

Rejoue le rapprocheur de la carte v0 (docs/couverture/carte_v0/mesures/compare_onisep.py, `rapprocheur` : même famille
au même UAI, UAI nettoyé et en capitales) sur la famille « école d'ingénieurs », contre une base donnée, et le compare à
ma règle (UAI porteur d'une fiche de type ecole_ingenieur). Lecture seule.

    python3 -I rejouer_608.py <actions.csv> <base.sqlite>
"""
import csv, hashlib, sqlite3, sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "docs/couverture/carte_v0/mesures"))
from compare_onisep import famille_onisep, rapprocheur, EQUIV_BASE  # noqa: E402

actions, base = Path(sys.argv[1]), Path(sys.argv[2])
print("brut", hashlib.sha256(actions.read_bytes()).hexdigest()[:12], "base", hashlib.sha256(base.read_bytes()).hexdigest()[:12])
print("familles de la base admises pour « école d'ingénieurs » :", EQUIV_BASE.get("école d'ingénieurs", {"école d'ingénieurs"}))
ing = [r for r in csv.DictReader(open(actions, encoding="utf-8-sig"), delimiter=";") if famille_onisep(r) == "école d'ingénieurs"]
carte = rapprocheur(base)
con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
uai_ing = {r[0] for r in con.execute("SELECT DISTINCT uai FROM formation WHERE type = 'ecole_ingenieur' AND uai IS NOT NULL")}
c = Counter((carte(r), r["ENS code UAI"] in uai_ing) for r in ing)
print(f"actions {len(ing)} ; règle de la carte : {sum(v for (a, _), v in c.items() if a)} ; ma règle : "
      f"{sum(v for (_, b), v in c.items() if b)}")
print("croisement (carte, moi) :", dict(c))
for r in ing:
    if carte(r) != (r["ENS code UAI"] in uai_ing):
        print("  écart :", carte(r), r["ENS code UAI"] in uai_ing, r["ENS code UAI"], "|", r["Lieu d'enseignement (ENS) libellé"][:60], "|", r["FOR type"].strip())
