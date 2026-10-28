"""Échantillon des paires chiffre-formation candidates « fausses » (etat_des_lieux.py), pour relecture à la main.

Tirage au sort fixé (graine 20261028) parmi les candidats du dernier brouillon des versions v2l à v2r. Pour chacun :
la ligne, la formation attribuée, ses valeurs de même unité dans la conversation, et les formations qui portent la
valeur. Le verdict de relecture est écrit dans `relecture_paires.md`, pas par ce script.

Usage : .venv/bin/python docs/chiffres/mesures/relecture_paires.py <dossier de sortie de etat_des_lieux> [n]
"""
from __future__ import annotations

import json
import random
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import etat_des_lieux as edl  # noqa: E402

VERSIONS = ("v2l", "v2n", "v2o", "v2p", "v2q", "v2r")


def main() -> int:
    dossier = Path(sys.argv[1])
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 40
    cands = json.loads((dossier / "paires_fausses.json").read_text(encoding="utf-8"))
    convs = edl.corpus()
    valeurs_de = {}
    for (fichier, cid), tours in convs.items():
        vals = []
        for _, _, x in sorted(tours, key=lambda z: (z[0], z[1])):
            vals = vals + [v for o in x["trace"]["outils"] for v in (o.get("valeurs") or [])]
            valeurs_de[(fichier, cid, x.get("turn"))] = (vals, x.get("version"))
    gardes = [c for c in cands if valeurs_de.get((c["fichier"], c["conv"], c["tour"]), ([], None))[1] in VERSIONS]
    random.Random(20261028).shuffle(gardes)
    print(f"candidats v2l à v2r : {len(gardes)} sur {len(cands)} ; échantillon : {min(n, len(gardes))}\n")
    for k, c in enumerate(gardes[:n], 1):
        vals, version = valeurs_de[(c["fichier"], c["conv"], c["tour"])]
        u = "pct" if c["unite"].startswith("frac") else c["unite"]
        print(f"#{k} [{version}] {c['fichier']} {c['conv']} t{c['tour']} servi={c.get('servi')}")
        print(f"   chiffre {c['valeur']} {c['unite']} ; candidats {c['candidats']} ; porteurs {c['porteurs']}")
        for i in c["candidats"]:
            siennes = sorted({(v["cle"], v["valeur"]) for v in vals if v["id"] == i and v["unite"] == u})
            print(f"   valeurs {u} de {i} : {siennes[:10]}")
        print(f"   ligne : {c['ligne'][:400]}")
        print(f"   segment : {c['segment'][:200]}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
