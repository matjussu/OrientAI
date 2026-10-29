"""Recette P2 (REGLE.md de ce dossier, avenant 1) : banc des questions L4, S1 à S15 et P1 à P8, lues par le lanceur de
l'éclaireur P2 (`results/demo/2026-10-29-p2-eclaireur/jouer.py`), jamais retapées ; version v2s, base P2 a54f69f9a042,
contrôle d'artefacts après le 1er tour (13779). Plafond de ce banc : 2,40 USD.
"""
import importlib.util
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
sys.path.insert(0, str(RACINE))
_s = importlib.util.spec_from_file_location("eclaireur_p2", RACINE / "results/demo/2026-10-29-p2-eclaireur/jouer.py")
P = importlib.util.module_from_spec(_s)
_s.loader.exec_module(P)
J = P.J
J.ICI = ICI
J.BASE_ATTENDUE = "a54f69f9a042"
GARDES = [f"S{k}" for k in range(1, 16)] + [f"P{k}" for k in range(1, 9)]
J.PLANS["recette_l4"] = [(q, m) for q, m in J.PLANS["p2_eclaireur"] if q in GARDES]
if [q for q, _ in J.PLANS["recette_l4"]] != GARDES:
    raise SystemExit(f"questions lues : {[q for q, _ in J.PLANS['recette_l4']]}")

from src.eval.multiversion import artefacts  # noqa: E402

artefacts.brancher(J)

if __name__ == "__main__":
    refus = P.E.temoin_cerveau()
    if refus:
        print(refus)
        sys.exit(1)
    sys.exit(J.main())
