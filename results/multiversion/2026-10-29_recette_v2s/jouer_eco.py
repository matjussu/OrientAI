"""Recette P2 (REGLE.md de ce dossier, section 3) : banc éco, E1 à E16, texte inchangé. Le lanceur du banc éco de la v2p
(`../2026-10-26_recette_v2p/jouer_eco.py`), inchangé, avec ce dossier pour les sorties, la version v2s et la base P2
a54f69f9a042 ; contrôle d'artefacts après le 1er tour (13779). Plafond de ce banc : 1,20 USD.
"""
import importlib.util
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
sys.path.insert(0, str(RACINE))
_s = importlib.util.spec_from_file_location("jouer_eco_v2p", ICI.parent / "2026-10-26_recette_v2p/jouer_eco.py")
E = importlib.util.module_from_spec(_s)
_s.loader.exec_module(E)
E.J.ICI = ICI
E.J.VERSIONS = ("v2s",)
E.J.BASE_ATTENDUE = "a54f69f9a042"

from src.eval.multiversion import artefacts  # noqa: E402

artefacts.brancher(E.J)

if __name__ == "__main__":
    refus = E.temoin_cerveau()
    if refus:
        print(refus)
        sys.exit(1)
    sys.exit(E.J.main())
