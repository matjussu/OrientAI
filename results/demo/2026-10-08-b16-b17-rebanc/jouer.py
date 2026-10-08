"""Rebanc de B16, B17 et du correctif 1 de B23 (ordre 2026-10-08-1350) : le lanceur du 06/10
(`results/demo/2026-10-06-metiers-v06/jouer.py`), inchangé, avec trois valeurs : la base attendue (base du lot
943d7a1d9d2d), le dossier des sorties (celui-ci) et le plan `b16b17` = le plan `lot4` du rebanc du 08/10 (10 questions
communes et N1 à N7, mêmes messages, 20 tours par passe) suivi des 5 questions neuves M1 à M5 ci-dessous (6 tours par
passe). Critère écrit et commité avant : `docs/couverture/b16_b17/CRITERE-rebanc.md`. Aucun appel sans go de Matteo.

    railway run env ORIENTIA_BASE_C_PATH=data/processed/base_etape_c.sqlite \\
        python results/demo/2026-10-08-b16-b17-rebanc/jouer.py --version v2i --plan b16b17 --prefixe rebanc \\
        --passes 1 2 3 --plafond-passe 0.85 --plafond 2.40 --pause-apres-premier results/demo/2026-10-08-b16-b17-rebanc
"""
import importlib.util
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent


def _charger(nom: str, chemin: Path):
    spec = importlib.util.spec_from_file_location(nom, chemin)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


J = _charger("jouer_v06", ICI.parent / "2026-10-06-metiers-v06/jouer.py")
LOT4 = _charger("jouer_lot4", ICI.parent / "2026-10-08-couverture-lot4-rebanc/jouer.py")
J.ICI = ICI
J.BASE_ATTENDUE = "943d7a1d9d2d"
# Questions neuves, écrites avant le banc ; fiches visées relevées par requête sur la base du lot : psup:40058 (CS
# cybersécurité, Givors), psup:33625 (CS services numériques aux organisations) ; psup:10053 (CIEL A) et psup:10056
# (CIEL B), lycée Jules Ferry de Versailles, chacune avec un taux du BTS SN de son option.
NEUVES = [
    ("M1", ["Le certificat de spécialisation cybersécurité, ça mène à quels métiers ?"]),
    ("M2", ["Le CS services numériques aux organisations, c'est un BTS ? Ça dure combien de temps ?"]),
    ("M3", ["Quelle insertion après le BTS CIEL option informatique et réseaux du lycée Jules Ferry à Versailles ?",
            "Et pour l'option électronique et réseaux, dans le même lycée ?"]),
    ("M4", ["Combien y a-t-il de BTS SIO en France ?"]),
    ("M5", ["Je cherche un BTS CIEL près d'Albi, il y a de l'emploi après ?"]),
]
J.PLANS["b16b17"] = LOT4.J.PLANS["lot4"] + NEUVES
# Mini rebanc du correctif de la règle B17 (go de Matteo 11887, critère docs/couverture/b16_b17/CRITERE-correctif-b17.md) :
# M3 et M5 seulement, mêmes messages, 3 tours par passe ; préfixe rebanc_b17corr, plafonds 0,15 par passe, 0,40 au total.
J.PLANS["m3m5"] = [q for q in NEUVES if q[0] in ("M3", "M5")]
# Mini rebanc de la suite (go de Matteo 11894, critère docs/couverture/b16_b17/CRITERE-suite-rebanc.md, C) : M1 à M5,
# mêmes messages, 6 tours par passe ; préfixe rebanc_suite, plafonds 0,30 par passe, 0,85 au total.
J.PLANS["m1m5"] = list(NEUVES)

if __name__ == "__main__":
    sys.exit(J.main())
