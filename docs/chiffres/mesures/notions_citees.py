"""Conception des chiffres désignés (ordre 2026-10-28-0840) : quelles notions portent les chiffres que le modèle écrit ?

Pour chaque chiffre adossé d'un dernier brouillon (versions v2l à v2r, corpus de `etat_des_lieux.py`), la notion de son
porteur (clé sans l'année, préfixe avant le premier point pour `insertion.*`, `cout.*`, `capacites_*`), et la part de
chiffres couverte par les N notions les plus citées. Sert à dimensionner le vocabulaire de désignation.
Usage : .venv/bin/python docs/chiffres/mesures/notions_citees.py
"""
from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import etat_des_lieux as edl  # noqa: E402
from src.v2 import verificateur as vf  # noqa: E402

VERSIONS = ("v2l", "v2n", "v2o", "v2p", "v2r")


def notion(cle: str) -> str:
    return cle.partition("@")[0]


def main() -> int:
    n, vus, annees = Counter(), set(), Counter()
    for (_, _), tours in edl.corpus().items():
        valeurs: list = []
        for _, _, x in sorted(tours, key=lambda z: (z[0], z[1])):
            t = x["trace"]
            valeurs = valeurs + [v for o in t["outils"] for v in (o.get("valeurs") or [])]
            b = [y for y in (t.get("brouillons") or []) if y]
            if not b or x.get("version") not in VERSIONS or b[0] in vus:
                continue
            vus.add(b[0])
            for c in vf.verifier(b[-1], valeurs)["adosses"]:
                cles = {notion(p["cle"]) for p in c["porteurs"]}
                n[sorted(cles)[0] if len(cles) == 1 else "|".join(sorted(cles)[:2]) + ("|..." if len(cles) > 2 else "")] += 1
                ans = {p["cle"].partition("@")[2] for p in c["porteurs"]}
                annees["une_annee" if len(ans) <= 1 else "plusieurs_annees_possibles"] += 1
    total = sum(n.values())
    print(f"chiffres adossés : {total} ; porteurs sur une ou plusieurs années : {dict(annees)}")
    cumul = 0
    for k, (cle, v) in enumerate(n.most_common(40), 1):
        cumul += v
        print(f"{k:3} {v:5} {100 * cumul / total:5.1f} %  {cle}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
