"""Recette P1 (REGLE.md de ce dossier, section 3) : banc éco, E1 à E16, texte inchangé. Le lanceur du banc éco de la v2p
(`../2026-10-26_recette_v2p/jouer_eco.py`), inchangé, avec ce dossier pour les sorties, la version v2r et la base L3.
Plafond de ce banc : 1,20 USD (REGLE, section 8).
"""
import importlib.util
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("jouer_eco_v2p", ICI.parent / "2026-10-26_recette_v2p/jouer_eco.py")
E = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(E)
E.J.ICI = ICI
E.J.VERSIONS = ("v2r",)
E.J.BASE_ATTENDUE = "53587eaf2615"

if __name__ == "__main__":
    refus = E.temoin_cerveau()
    if refus:
        print(refus)
        sys.exit(1)
    sys.exit(E.J.main())
