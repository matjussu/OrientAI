"""Latence des recherches sur une base (lot L3, ordre 2026-10-27-1345) : mêmes appels que la mesure de la base P1 du lot
L2 (`docs/couverture/l2/mesures/recherches_base_p1.json`), médiane de 5 par appel, code servi de `src/v2`, hors ligne.
Lecture seule.

    unshare -rn python docs/couverture/l3/mesurer_recherches.py <base.sqlite> <sortie.json>
"""
import json
import statistics
import sys
import time
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
from src.eval.couverture.acces import outils_servis  # noqa: E402
from src.v2.pipeline import EtatConversation  # noqa: E402

APPELS = [(x["outil"], x["arguments"]) for x in
          json.loads((RACINE / "docs/couverture/l2/mesures/recherches_base_p1.json").read_text(encoding="utf-8"))]


def main(base: str, sortie: str) -> int:
    o = outils_servis(base, False)
    out = []
    for outil, args in APPELS:
        durees, texte = [], ""
        for _ in range(5):
            t0 = time.perf_counter()
            texte = o.executer(outil, json.dumps(args, ensure_ascii=False), EtatConversation()).texte
            durees.append((time.perf_counter() - t0) * 1000)
        out.append({"outil": outil, "arguments": args, "mediane_ms": round(statistics.median(durees), 1),
                    "premiere_ligne": texte.splitlines()[1] if len(texte.splitlines()) > 1 else texte[:200]})
        print(outil, json.dumps(args, ensure_ascii=False), out[-1]["mediane_ms"])
    Path(sortie).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(*sys.argv[1:3]))
