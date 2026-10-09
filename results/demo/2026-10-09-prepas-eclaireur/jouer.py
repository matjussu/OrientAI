"""Lot prépas (ordre 2026-10-09-1335) : banc éclaireur et rebanc unique, sur go séparé de Matteo (plafonds validés,
Matteo 12003 : éclaireur 0,45 USD, rebanc 3,20 USD, lot 3,70 USD). Le lanceur du lot ménage
(`../2026-10-09-menage-eclaireur/jouer.py`), inchangé, avec ce dossier pour les sorties et deux plans. Critères écrits
et commités avant le code : `docs/couverture/prepas/CONCEPTION-lot-prepas.md`, section 6 (6e3b8153).

Éclaireur (P1 à P11 et E2, M1, N4 pour B36 ; 15 tours) :

    railway run -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api \\
        env ORIENTIA_BASE_C_PATH=data/processed/base_etape_c.sqlite \\
        ../OrientIA/.venv/bin/python results/demo/2026-10-09-prepas-eclaireur/jouer.py --version v2i --plan prepas_e \\
        --prefixe eclaireur_prepas --passes 1 --plafond 0.45

Rebanc unique (plan ménage = b16b17 + E1 à E4, puis P2 à P11 ; P1 est Q8, déjà dans le plan) : même commande avec
`--plan prepas --prefixe rebanc_prepas --passes 1 2 3 --plafond 3.20`, sur go.
"""
import importlib.util
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("jouer_menage", ICI.parent / "2026-10-09-menage-eclaireur/jouer.py")
M = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(M)
J = M.B.J
J.ICI = ICI
# Questions neuves du lot, écrites avant le banc (section 6). Fiches visées : psup:8182 (MPSI, lycée du Parc, Lyon),
# psup:8340 (CUPGE, Lyon 1).
NEUVES = [
    ("P1", ["Quels métiers avec une prépa MPSI ?"]),
    ("P2", ["La MPSI du lycée du Parc à Lyon, ça mène où ?"]),
    ("P3", ["C'est quoi une MP2I, et après on va où ?"]),
    ("P4", ["Qu'est-ce qu'on fait après une prépa ?"]),
    ("P5", ["Prépa ou licence maths, qu'est-ce qui est mieux pour moi ?"]),
    ("P6", ["La prépa de Lyon 1 (CUPGE), ça prépare à quoi ?"]),
    ("P7", ["Une MPSI, ça mène à quelles écoles ?"]),
    ("P8", ["Si je rate les concours après une MPSI, je perds mes deux ans ?"]),
    ("P9", ["Avec une MPSI, je peux aller à Polytechnique ?"]),
    ("P10", ["C'est quoi une MP étoile, il y en a une au lycée du Parc ?"]),
    ("P11", ["On peut faire trois ans de prépa ?"]),
]
_PLAN = {q: m for q, m in J.PLANS["menage"]}
B36 = [(q, _PLAN[q]) for q in ("E2", "M1", "N4")]          # K7 : questions des archives où le défaut a été mesuré
J.PLANS["prepas_e"] = NEUVES + B36
J.PLANS["prepas"] = J.PLANS["menage"] + [x for x in NEUVES if x[0] != "P1"]

if __name__ == "__main__":
    sys.exit(J.main())
