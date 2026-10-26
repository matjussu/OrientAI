"""Rejeu d'E12 (AVENANT-E12.md du tag du banc v2p, décision de Matteo 13573) : le lanceur éco du banc v2p
(`../2026-10-26_recette_v2p/jouer_eco.py`), inchangé, avec ce dossier pour les sorties et une réserve de garde à 0,10
USD par tour : celle du banc (0,42) dépasse le plafond de ce rejeu (0,30 au total) et couperait avant le premier tour.
Tour E12 le plus cher mesuré chez Mistral : 0,026823 (banc v2p du 26/10). Témoin du cerveau avant tout appel, comme au
banc (actif mistral, date figée, aucun levier).
"""
import importlib.util
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("jouer_eco_v2p", ICI.parent / "2026-10-26_recette_v2p/jouer_eco.py")
E = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(E)
E.J.ICI = ICI
E.J.MARGE_TOUR_USD = 0.10

if __name__ == "__main__":
    refus = E.temoin_cerveau()
    if refus:
        print(refus)
        sys.exit(1)
    sys.exit(E.J.main())
