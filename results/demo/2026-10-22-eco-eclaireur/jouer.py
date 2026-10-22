"""Lot 1 éco-gestion (ordre 2026-10-22-1450), banc éclaireur de la v2n : 16 tours, plafond dur de l'ordre (10 USD au
total pour le lot, éclaireur environ 1 USD). AUCUN tour sans le go de Matteo relayé par Jarvis, après le point d'étape.
Le lanceur des lots précédents (`../2026-10-09-prepas-eclaireur/jouer.py`), inchangé, avec ce dossier pour les sorties.
Questions écrites et commitées avant le banc (critères : docs/domaines/eco_gestion/lot1/RAPPORT-lot1.md, section 7).

Commande, depuis le worktree `~/projets/OrientIA-wt-eco` (la base relative y est celle du lot) :

    railway run -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api \\
        env ORIENTIA_BASE_C_PATH=data/processed/base_etape_c.sqlite \\
        ../OrientIA/.venv/bin/python results/demo/2026-10-22-eco-eclaireur/jouer.py --version v2n \\
        --plan eco_e --prefixe eclaireur_eco --passes 1 --plafond 1.20
"""
import importlib.util
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("jouer_prepas", ICI.parent / "2026-10-09-prepas-eclaireur/jouer.py")
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)
J = P.J
J.ICI = ICI
# Base du lot, relue (Matteo 13393), R1 retirée des BUT (Matteo, 22/10) : fichier relevé le 22/10, canonique
# 3bf1c42f6f27 (le lanceur refuse toute autre base).
J.BASE_ATTENDUE = "2e84c02478c2"
# Garde de plafond : aucun tour de ces questions n'est mesuré ; marge = le tour le plus cher mesuré dans un lot
# précédent (0,164514, S1.1 du lot PASS/LAS, results/demo/2026-10-10-pass-las-eclaireur/RAPPORT.md).
J.MARGE_TOUR_USD = 0.164514
NEUVES = [
    ("E1", ["Je veux faire une licence d'économie à Lyon, c'est sélectif ?"]),
    ("E2", ["C'est quoi la différence entre une prépa ECG et une licence d'économie-gestion ?"]),
    ("E3", ["Prépa ECG à Bordeaux, quel lycée prendre ?"]),
    ("E4", ["BUT GEA ou BUT TC, lequel pour travailler dans le commerce ?"]),
    ("E5", ["Le DCG, ça mène à quels métiers ? Et qu'est-ce qu'on fait après ?"]),
    ("E6", ["Quelles écoles de commerce post-bac à Paris, avec un bachelor ?"]),
    ("E7", ["Avec une licence d'économie, je peux aller en master finance à Paris ?"]),
    ("E8", ["Le master monnaie banque finance assurance, ça débouche sur quoi ?"]),
    ("E9", ["La licence AES, c'est quoi et ça mène où ?"]),
    ("E10", ["Je veux faire une double licence droit et économie, c'est où ?"]),
    ("E11", ["Je veux faire une licence de droit à Toulouse, c'est sélectif ?"]),
    ("E12", ["La licence sciences des organisations de Dauphine, c'est sélectif ?"]),
    ("E13", ["Une licence de gestion en alternance près de Lille, ça existe ?"]),
    ("E14", ["Quels masters après une licence économie et gestion ?"]),
    ("E15", ["Licence d'informatique à Rennes, c'est sélectif ?"]),
    # Revue de Jarvis du 22/10 (B132) : un élève de PCSI ne doit pas lire « physique-chimie non couverte ».
    ("E16", ["Je suis en terminale et je vise une prépa PCSI, c'est comment et ça mène où ?"]),
]
J.PLANS["eco_e"] = NEUVES

if __name__ == "__main__":
    sys.exit(J.main())
