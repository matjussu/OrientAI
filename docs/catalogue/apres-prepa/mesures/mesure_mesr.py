"""MESR-SIES, effectifs CPGE 2025-2026 (Etalab 2.0) : quelles 2e années, dans combien de lycées (ordre 2026-11-18-2030).

Même fichier que le lot prépas d'octobre (sources du lot 7, sha256 be068ec03130), lu pour toutes les filières. Le
fichier a une ligne par lycée, spécialité, année et sexe : on compte des UAI distincts, pas des lignes.

    python3 -I mesure_mesr.py <mesr_cpge_effectifs_2025-26.csv> <sortie.json>
"""
import csv, hashlib, json, sys
from collections import defaultdict
from pathlib import Path

f, sortie = sys.argv[1:3]
assert hashlib.sha256(Path(f).read_bytes()).hexdigest()[:12] == "be068ec03130"
uai = defaultdict(set)
eleves = defaultdict(int)
for x in csv.DictReader(open(f, encoding="utf-8-sig"), delimiter=";"):
    if x["degre_d_etudes"] == "2":
        cle = f"{x['filiere']} | {x['specialite']}"
        uai[cle].add(x["uai"])
        eleves[cle] += int(float(x["nombre_d_eleves"] or 0))   # le fichier écrit « 28.0 »
out = {k: {"lycees": len(v), "eleves": eleves[k]} for k, v in sorted(uai.items())}
json.dump(out, open(sortie, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for k, v in out.items():
    print(f"{v['lycees']:4} lycées {v['eleves']:6} élèves  {k}")
