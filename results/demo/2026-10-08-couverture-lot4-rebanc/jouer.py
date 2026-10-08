"""Rebanc unique de B15 et du lot 4 de la couverture (ordre 2026-10-08-0820) : le lanceur du 06/10
(`results/demo/2026-10-06-metiers-v06/jouer.py`), inchangé, avec trois valeurs : la base attendue (base relue
0174aadc8313), le dossier des sorties (celui-ci) et le plan `lot4` = les 10 questions communes du rebanc du 07/10
(plan `banc`, mêmes messages, 12 tours par passe) suivies des 7 questions neuves ci-dessous (8 tours par passe).
Critère écrit et commité avant : `CRITERE.md` (même dossier).

    railway run env ORIENTIA_BASE_C_PATH=data/processed/base_etape_c.sqlite \\
        python results/demo/2026-10-08-couverture-lot4-rebanc/jouer.py --version v2i --plan lot4 --prefixe rebanc \\
        --passes 1 2 3 --plafond-passe 0.70 --plafond 2.00 --pause-apres-premier results/demo/2026-10-08-couverture-lot4-rebanc
"""
import importlib.util
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("jouer_v06", ICI.parent / "2026-10-06-metiers-v06/jouer.py")
J = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(J)
J.ICI = ICI
J.BASE_ATTENDUE = "0174aadc8313"
# Questions neuves (identifiants N1 à N7), écrites avant le banc ; fiches visées relevées par requête sur la base relue :
# N2 psup:3053 (IUT de La Rochelle, parcours A et C lus), N3 psup:35520 (IUT de la Martinique, aucun parcours publié).
NEUVES = [
    ("N1", ["Je suis en terminale, je pense au BTS SIO. Quels métiers je pourrai faire après ?"]),
    ("N2", ["Le BUT Informatique de l'IUT de La Rochelle, quels parcours il propose et vers quels métiers ?"]),
    ("N3", ["Je regarde le BUT Informatique de l'IUT de la Martinique : quels parcours et quels métiers ?"]),
    ("N4", ["Quels métiers après un BTS CIEL option informatique et réseaux ?",
            "Et avec l'option électronique et réseaux ?"]),
    ("N5", ["Avec un BUT Science des données parcours visualisation, est-ce que je peux devenir data analyst ?"]),
    ("N6", ["Avec une licence informatique, est-ce que je peux devenir prof au lycée ?"]),
    ("N7", ["Je veux enseigner l'informatique (NSI) au lycée, quel parcours d'études ?"]),
]
J.PLANS["lot4"] = J.PLAN_COMPLET + NEUVES

if __name__ == "__main__":
    sys.exit(J.main())
