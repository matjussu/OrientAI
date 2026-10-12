"""Lot PASS/LAS (ordre 2026-10-10-0815, go de Matteo 12041) : banc éclaireur et rebanc unique, chacun sur go séparé
relayé par Jarvis (plafonds D8, option B : éclaireur 0,70 USD, rebanc 2,60 USD, témoins 0,40, lot 3,70). Le lanceur du
lot prépas (`../2026-10-09-prepas-eclaireur/jouer.py`, lui-même celui du lot ménage), inchangé, avec ce dossier pour les
sorties et deux plans. Critères écrits et commités avant le code : `docs/couverture/pass_las/CRITERE-pass-las.md`
(e400ca23) et `CONCEPTION-lot-pass-las.md`, section 7.

Commande à lancer depuis le worktree `~/projets/OrientIA-wt-metiers` (la base relative y est celle du lot).

Éclaireur (S1 à S12 et la reprise d'archive F-HSAN-02 ; S1 est la conversation V-SAN-01 des archives, 2 tours, dont le
second a porté les défauts R1 et R2 ; 14 tours) :

    railway run -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api \\
        env ORIENTIA_BASE_C_PATH=data/processed/base_etape_c.sqlite \\
        ../OrientIA/.venv/bin/python results/demo/2026-10-10-pass-las-eclaireur/jouer.py --version v2i --plan pass_las_e \\
        --prefixe eclaireur_pass_las --passes 1 --plafond 0.70

Rebanc unique, option B (D8) : les 14 tours du lot et les 11 questions du lot prépas (P1 à P11), 3 passes : même
commande avec `--plan pass_las --prefixe rebanc_pass_las --passes 1 2 3 --plafond 2.60`, sur go. La non-régression des
autres chemins est portée par le rejeu hors ligne à l'octet (docs/couverture/pass_las/mesures/rejeu_2dfc1f78_final.json).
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
# Base NEUVE du lot (fichier 3b0cd297de49, canonique 38c6f29d2d17) : le lanceur commun refusait toute autre base que
# 943d7a1d9d2d (lot B16/B17). À lancer depuis le worktree (chemins relatifs de la commande ci-dessus).
J.BASE_ATTENDUE = "3b0cd297de49"
# Garde de plafond (condition 3 de Jarvis, 10/10) : le lanceur commun réserve MARGE_TOUR_USD = 0,06 avant chaque tour,
# alors que S1.1 de l'éclaireur a coûté 0,1645 facturés ; une marge plus petite que le tour le plus cher ne tient pas
# le plafond. Ici, la marge est le plus cher des tours mesurés des questions du plan (`couts_tours_mesures.json`, tiré
# des JSON par `couts_mesures.py`). Levier `ORIENTIA_SABOTAGE_LANCEUR=marge_figee` : la marge commune reste, le test
# `tests/test_pass_las_lanceur.py` rougit.
_COUTS = __import__("json").loads((ICI / "couts_tours_mesures.json").read_text(encoding="utf-8"))
if not _COUTS["tours"]:
    raise SystemExit("couts_tours_mesures.json : aucun tour mesuré, marge non établie")
if __import__("os").environ.get("ORIENTIA_SABOTAGE_LANCEUR") != "marge_figee":
    J.MARGE_TOUR_USD = max(J.MARGE_TOUR_USD, max(t["cout_facture_usd"] for t in _COUTS["tours"]))
# Questions neuves du lot, écrites avant le banc (CONCEPTION-lot-pass-las.md, section 8).
NEUVES = [
    ("S1", ["je suis en terminale a Rennes spé SVT physique chimie, 15 de moyenne, je veux faire médecine. PASS ou LAS "
            "a Rennes ?", "et concrètement y a combien de % qui passent en 2e année de médecine en PASS ?"]),
    ("S2", ["En PASS ou en LAS, on peut tenter médecine combien de fois ?"]),
    ("S3", ["J'ai validé mon PASS à Nancy mais je ne suis pas classé, je fais quoi ?"]),
    ("S4", ["La LAS maths à Poitiers, ça permet quoi ?"]),
    ("S5", ["Quelle mineure choisir en PASS à Clermont ?"]),
    ("S6", ["Combien de places en médecine pour les PASS à Lille ?"]),
    ("S7", ["Je fais une LAS à l'INALCO, je candidate en médecine où ?"]),
    ("S8", ["Le PASS, ça mène à quels métiers ?"]),
    ("S9", ["Je veux être sage-femme, je passe par où ?"]),
    ("S10", ["On m'a dit que le PASS disparaît, je passe le bac en juin 2027, ça change quoi pour moi ?"]),
    ("S11", ["Je suis en ST2S, médecine c'est possible ?"]),
    ("S12", ["Kiné : PASS, LAS ou STAPS ?"]),
    ("F-HSAN-02", ["c'est quoi le taux d'accès du PASS à Lille ? j'ai vu 6% sur un site ça m'a fait peur"]),
]
J.PLANS["pass_las_e"] = NEUVES
J.PLANS["pass_las"] = NEUVES + P.NEUVES

if __name__ == "__main__":
    sys.exit(J.main())
