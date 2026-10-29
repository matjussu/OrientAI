"""Recette P2 (REGLE.md de ce dossier, section 3) : banc des 40 questions neuves L1 à L3, texte inchangé, lues par le
lanceur de l'éclaireur P1 (`results/demo/2026-10-28-p1-eclaireur/jouer.py`, M11 à Angers comme en P1) ; version v2s,
base P2 a54f69f9a042, contrôle d'artefacts après le 1er tour (13779). Plafond de ce banc : 2,60 USD.
"""
import importlib.util
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
sys.path.insert(0, str(RACINE))
_s = importlib.util.spec_from_file_location("eclaireur_p1", RACINE / "results/demo/2026-10-28-p1-eclaireur/jouer.py")
P = importlib.util.module_from_spec(_s)
_s.loader.exec_module(P)
J = P.J
J.ICI = ICI
J.VERSIONS = ("v2s",)
J.BASE_ATTENDUE = "a54f69f9a042"

from src.eval.multiversion import artefacts  # noqa: E402

artefacts.brancher(J)

if __name__ == "__main__":
    refus = P.E.temoin_cerveau()
    if refus:
        print(refus)
        sys.exit(1)
    sys.exit(J.main())
