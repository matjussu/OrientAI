"""Rejeu de l'éclaireur L3 après l'arrêt du 30/10 (ARRET.md ; décision de Jarvis du 30/10) : archive le premier passage
(`*_passage1.jsonl`, une fois), puis retire des fichiers joués les conversations à rejouer, pour que le lanceur les
rejoue (il saute les conversations complètes). Gardées du premier passage : les conversations sans AUCUN tour coupé sur
AUCUN des deux bras (le plafond par appel ne les a pas touchées). Rejouées : les autres, plus celles jamais jouées.
Rend la liste à passer en CONVS_REJEU, dans l'ordre du tirage. Aucun appel.
Usage : python3 preparer_rejeu.py
"""
import json
import shutil
from pathlib import Path

ICI = Path(__file__).resolve().parent
ORDRE = (  # ordre de jouer.sh
    "V-SAN-10 V-INF-08 V-INF-12 V-INF-20 V-SAN-01 V-SAN-19 V-INF-04 V-SAN-20 V-INF-14 V-MAT-14 V-INF-17 V-INF-18".split())
lignes = {}
for f in ("v2t", "v2u"):
    src, arch = ICI / f"{f}__vertical.jsonl", ICI / f"{f}__vertical_passage1.jsonl"
    if not arch.exists():
        shutil.copy2(src, arch)
    lignes[f] = [json.loads(x) for x in arch.open(encoding="utf-8")]
touchees = {x["id"] for f in lignes for x in lignes[f] if (x.get("trace") or {}).get("echeance")}
jouees = {f: {x["id"] for x in lignes[f]} for f in lignes}
gardees = [c for c in ORDRE if c not in touchees and all(c in jouees[f] for f in lignes)]
rejouees = [c for c in ORDRE if c not in gardees]
# La 1re conversation sert de sonde du débit (garde_debit.py, arrêt sous 140/s) : une conversation à 1 tour en tête,
# pour que la sonde coûte au plus environ 0,3 USD (protocole accordé par Jarvis le 30/10).
TOURS = json.load(open(ICI / "tirage.json", encoding="utf-8"))["tours"]
courte = next((c for c in rejouees if TOURS[c] == 1), None)
if courte:
    rejouees = [courte] + [c for c in rejouees if c != courte]
for f in lignes:
    (ICI / f"{f}__vertical.jsonl").write_text(
        "".join(json.dumps(x, ensure_ascii=False) + "\n" for x in lignes[f] if x["id"] in gardees), encoding="utf-8")
print(json.dumps({"gardees": gardees, "rejouees": rejouees}, ensure_ascii=False))
print("CONVS_REJEU=\"" + " ".join(rejouees) + "\"")
