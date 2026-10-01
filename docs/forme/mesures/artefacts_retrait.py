"""Artefacts que le retrait des marqueurs crée dans le texte affiché (constat du lot B, relevé par Jarvis sur F-HSAN-09).

    python docs/forme/mesures/artefacts_retrait.py [--tag 2026-10-01_v2f]

Quand le modèle écrit des identifiants À LA PLACE des noms (« au nombre de 7 : [[psup:1]] [[psup:2]], avec... »), le
retrait laisse une ponctuation orpheline (« au nombre de 7 :, avec »). On compte, sur le texte avec marqueurs puis sur le
texte affiché, cinq motifs : ponctuation qui se suit, parenthèses vides, puce vide, cellule vide, deux-points en fin de
ligne. Un motif est attribué au retrait s'il est plus fréquent après qu'avant (marqueurs remplacés par un mot neutre).
Témoin positif : F-HSAN-09.0 doit sortir. 0 appel API.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
from src.v2 import designation as des  # noqa: E402

MOTIFS = [re.compile(p, re.M) for p in (r"[:;,]\s*[,.;:]", r"\(\s*[,;]?\s*\)", r"^\s*[-*]\s*$", r"\|\s*\|", r":\s*$")]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="2026-10-01_v2f")
    a = ap.parse_args()
    tours, touches = 0, []
    for f in sorted((RACINE / "results/multiversion" / a.tag).glob("**/v2f__*.jsonl")):
        for ligne in f.read_text(encoding="utf-8").splitlines():
            r = json.loads(ligne)
            d = (r.get("trace") or {}).get("reponse_designee") or ""
            if not des.ecrits(d):
                continue
            tours += 1
            net, neutre = des.retirer(d), des.MARQUEUR.sub("X", d)
            crees = [net[max(0, m.start() - 50):m.end() + 20] for x in MOTIFS if len(x.findall(net)) > len(x.findall(neutre))
                     for m in x.finditer(net)]
            if crees:
                touches.append({"id": r["id"], "tour": r["turn"], "extraits": crees[:2]})
    print(json.dumps({"tours_avec_marqueurs": tours, "tours_avec_artefact": len(touches), "detail": touches},
                     ensure_ascii=False, indent=1))
    if not any(t["id"] == "F-HSAN-09" for t in touches) and a.tag == "2026-10-01_v2f":
        print("témoin positif F-HSAN-09 absent : la mesure est aveugle", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
