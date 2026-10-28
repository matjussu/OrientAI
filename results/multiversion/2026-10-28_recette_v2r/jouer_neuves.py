"""Recette P1 (REGLE.md de ce dossier, section 3) : banc des 40 questions neuves, après les correctifs de l'éclaireur.
Le lanceur de l'éclaireur (`results/demo/2026-10-28-p1-eclaireur/jouer.py`, questions lues par script), inchangé, avec
ce dossier pour les sorties. Plafond de ce banc : 4,00 USD (REGLE, section 8).
"""
import importlib.util
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("eclaireur_p1", ICI.parents[1] / "demo/2026-10-28-p1-eclaireur/jouer.py")
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)
P.J.ICI = ICI

if __name__ == "__main__":
    refus = P.E.temoin_cerveau()
    if refus:
        print(refus)
        sys.exit(1)
    sys.exit(P.J.main())
