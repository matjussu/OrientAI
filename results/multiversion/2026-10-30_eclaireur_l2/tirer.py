"""Éclaireur du lot L2 (docs/vitesse/lot3/CONCEPTION-L2.md, section 6) : tirage des conversations. 0 USD, lecture seule.

Vivier : les conversations du banc vertical dont un tour a eu une réécriture due aux SEULS chiffres (réécrite ou coupée
pendant) dans les 165 tours de la phase 0 (`docs/vitesse/lot3/mesures/phase0.py`, `causes_reecriture`, sur la branche
`feat/verificateur-chiffres`). Tirage : 4 par domaine, graine 30102026, conversations entières (tous leurs tours).
Sortie : `tirage.json` à côté de ce fichier.
Usage : python3 tirer.py <racine du worktree feat/verificateur-chiffres>
"""
from __future__ import annotations

import json
import os
import random
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
GRAINE = 30102026
PAR_DOMAINE = 4
BANC = Path.home() / "projets/_orientai-ref/verticale-2026-09/battery_verticale.json"


def vivier(racine: str) -> list[str]:
    sys.path.insert(0, os.path.join(racine, "docs/vitesse/lot2/mesures"))
    sys.path.insert(0, os.path.join(racine, "docs/vitesse/lot3/mesures"))
    sys.path.insert(0, racine)
    import phase0
    from commun import roles, tours_banc
    convs = set()
    for chemin in phase0.JEUX.values():
        for t in tours_banc(chemin):
            if t["appels"] is None or phase0.causes_reecriture(t["trace"]) != {"chiffres"}:
                continue
            if any(r.startswith("REECRITURE") for r in roles(t)) or t["echeance"]:
                convs.add(t["id"].rsplit(".", 1)[0])
    return sorted(convs)


def main() -> None:
    v = vivier(sys.argv[1])
    doc = json.loads(BANC.read_text(encoding="utf-8"))
    par_conv = {it["id"]: len(it["turns"]) for it in doc["items"]}      # format du banc vertical : items, turns
    rng = random.Random(GRAINE)
    tires = []
    for dom in ("INF", "SAN", "MAT"):
        pool = [c for c in v if f"-{dom}-" in c]
        tires += sorted(rng.sample(pool, PAR_DOMAINE))
    sortie = {"graine": GRAINE, "vivier": v, "tirees": tires, "tours": {c: par_conv[c] for c in tires},
              "total_tours": sum(par_conv[c] for c in tires)}
    (ICI / "tirage.json").write_text(json.dumps(sortie, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(sortie, ensure_ascii=False))


if __name__ == "__main__":
    main()
