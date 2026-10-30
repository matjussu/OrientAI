"""Éclaireur du lot L3 (docs/vitesse/lot3/CONCEPTION-L3.md, section 5) : tirage des conversations. 0 USD, lecture seule.

Vivier : les conversations du banc vertical, classées par le type de besoin de leurs tours (`TYPES` de
`docs/vitesse/lot3/mesures/besoins.py`, branche `feat/verificateur-chiffres`, classement à la main du 30/10). Les 12
conversations de l'éclaireur L2 (`../2026-10-30_eclaireur_l2/tirage.json`) sont écartées : chaque éclaireur voit
d'autres conversations. Tirage : 2 conversations par type visé (A formation nommée, C critères et rayon, D voie de santé
et règles, E coût, F salaire et insertion, G orientation vague et profil), dans cet ordre, graine 30102027, sans remise ;
conversations entières. Le vivier de D est restreint aux conversations de santé (V-SAN) : le critère de M1 porte sur les
tours de santé, et le 1er tirage, sur tout D, avait donné deux réorientations d'informatique (V-INF-06, V-INF-09). Sortie : `tirage.json` à côté de ce fichier.
Usage : python3 tirer.py <racine du worktree feat/verificateur-chiffres>
"""
from __future__ import annotations

import json
import random
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
GRAINE = 30102027
PAR_TYPE = 2
VISES = ("A", "C", "D", "E", "F", "G")
BANC = Path.home() / "projets/_orientai-ref/verticale-2026-09/battery_verticale.json"


def main() -> None:
    racine = Path(sys.argv[1])
    sys.path.insert(0, str(racine / "docs/vitesse/lot2/mesures"))
    sys.path.insert(0, str(racine / "docs/vitesse/lot3/mesures"))
    sys.path.insert(0, str(racine))
    from besoins import TYPES
    ecartees = set(json.loads((ICI.parent / "2026-10-30_eclaireur_l2/tirage.json").read_text(encoding="utf-8"))["tirees"])
    par_type: dict[str, set[str]] = {}
    for tour, t in TYPES.items():
        par_type.setdefault(t, set()).add(tour.rsplit(".", 1)[0])
    doc = json.loads(BANC.read_text(encoding="utf-8"))
    par_conv = {it["id"]: len(it["turns"]) for it in doc["items"]}
    rng = random.Random(GRAINE)
    tires: list[str] = []
    detail = {}
    for t in VISES:
        pool = sorted(c for c in par_type[t] - ecartees - set(tires) if t != "D" or c.startswith("V-SAN-"))
        pris = sorted(rng.sample(pool, PAR_TYPE))
        detail[t] = pris
        tires += pris
    sortie = {"graine": GRAINE, "ecartees_l2": sorted(ecartees), "par_type": detail, "tirees": tires,
              "types_des_tours": {c: {k: v for k, v in TYPES.items() if k.rsplit(".", 1)[0] == c} for c in tires},
              "tours": {c: par_conv[c] for c in tires}, "total_tours": sum(par_conv[c] for c in tires)}
    (ICI / "tirage.json").write_text(json.dumps(sortie, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(sortie, ensure_ascii=False))


if __name__ == "__main__":
    main()
