"""Lot insertion (ordre 2026-10-12-1120, go de Matteo 12106 ; go de l'éclaireur relayé par Jarvis le 12/10, 11:23Z) :
banc éclaireur, puis rebanc unique sur go SÉPARÉ de Matteo (D6). Plafonds D12 : éclaireur 1,10 USD (dur : arrêt propre
si atteint, questions non jouées rapportées, aucun relèvement), rebanc 2,40, témoins 0,40. Le lanceur du lot prépas
(`../2026-10-09-prepas-eclaireur/jouer.py`, lui-même celui des lots ménage et B16/B17), inchangé, avec ce dossier pour
les sorties et deux plans. Critères et questions écrits et commités avant le banc :
`docs/couverture/insertion/CONCEPTION-lot-insertion.md`, sections 6, 7, 9.5 et 10 (N17 ajoutée sur la décision A de
Matteo pour les BUT Génie biologique, 12/10).

Commande à lancer depuis le worktree `~/projets/OrientIA-wt-insertion` (la base relative y est celle du lot).

Éclaireur (N1 à N17, 17 tours) :

    railway run -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api \\
        env ORIENTIA_BASE_C_PATH=data/processed/base_etape_c.sqlite \\
        ../OrientIA/.venv/bin/python results/demo/2026-10-12-insertion-eclaireur/jouer.py --version v2i \\
        --plan insertion_e --prefixe eclaireur_insertion --passes 1 --plafond 1.10

Rebanc unique : `--plan insertion --prefixe rebanc_insertion --passes 1 2 3 --plafond 2.40`, sur go de Matteo
(12124), après vérification de Jarvis ; base 9b47dad5f5e5, marge 0,049273. La
non-régression des autres chemins est portée par le rejeu hors ligne à l'octet
(`docs/couverture/insertion/mesures/rejeu_classement_de0392a2.json`, 0 inattendu).
"""
import importlib.util
import json
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("jouer_prepas", ICI.parent / "2026-10-09-prepas-eclaireur/jouer.py")
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)
J = P.J
J.ICI = ICI
# Base du lot : 77eb9bed44c5 / 68ab218c61f8 à l'éclaireur (CONCEPTION 10.1) ; depuis les correctifs D-1 et D-4 (go de
# Matteo 12124), 9b47dad5f5e5 / 5b35c7eeebe1. Le lanceur refuse toute autre base.
J.BASE_ATTENDUE = "9b47dad5f5e5"
# Garde de plafond : le lanceur réserve une marge avant chaque tour. À l'éclaireur, aucun tour de ces questions n'était
# mesuré : 0,164514, le plus cher du lot PASS/LAS. Pour le rebanc (go de Matteo 12124, marge 0,049273) : le plus cher
# des 17 tours mesurés à l'éclaireur de CE lot (N12.1), lu dans son JSON.
_ECL = json.loads((ICI / "reponses_eclaireur_insertion_v2i.json").read_text(encoding="utf-8"))
_TOURS = [t["cout_facture_usd"] for c in _ECL["conversations"] for t in c["tours"] if t.get("cout_facture_usd")]
if len(_TOURS) != 17:
    raise SystemExit(f"éclaireur : {len(_TOURS)} tours mesurés au lieu de 17, marge non établie")
J.MARGE_TOUR_USD = max(_TOURS)
# Questions neuves du lot, écrites avant le banc (CONCEPTION 7 et 9.5 ; N17 : psup:3443, BUT Génie biologique parcours
# diététique et nutrition, IUT de Périgueux, sans taux propre, 19 sortants, national « BUT GENIE BIOLOGIQUE »).
NEUVES = [
    ("N1", ["BTS diététique à Montpellier, il y a du boulot après ?"]),
    ("N2", ["Le BTS analyses de biologie médicale au lycée Marie Curie de Versailles, ça débouche sur un emploi ?"]),
    ("N3", ["BTS biologie médicale ou BTS diététique et nutrition, lequel insère le mieux ?"]),
    ("N4", ["C'est un nouveau diplôme le BTS diététique et nutrition ? Les chiffres d'insertion valent quoi alors ?"]),
    ("N5", ["Je veux un BTS SIO en alternance à Paris, ça embauche après ?"]),
    ("N6", ["BTS SIO en apprentissage à Sciences-U Lyon, ils deviennent quoi après ?"]),
    ("N7", ["BTS CIEL en alternance près de Montpellier, c'est quoi l'insertion ?"]),
    ("N8", ["BTS SIO en alternance à Rennes, quel taux d'emploi ?"]),
    ("N9", ["Licence de maths à Rennes, on trouve du travail après ?"]),
    ("N10", ["Licence info ou BUT info pour trouver un job vite ?"]),
    ("N11", ["La licence MIASHS, c'est quoi le taux d'insertion ?"]),
    ("N12", ["Double licence maths-info, ça insère bien ?"]),
    ("N13", ["BUT informatique à Calais, les diplômés trouvent du travail ?"]),
    ("N14", ["Le master MIAGE de Nanterre, quelle insertion ?"]),
    ("N15", ["Master maths et applications à Rouen, ça débouche sur quoi en emploi ?"]),
    ("N16", ["Master science des données à Rouen, taux d'emploi ?"]),
    ("N17", ["Le BUT génie biologique diététique à Périgueux, on trouve du travail après ?"]),
]
J.PLANS["insertion_e"] = NEUVES
J.PLANS["insertion"] = NEUVES

if __name__ == "__main__":
    sys.exit(J.main())
