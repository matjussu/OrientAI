"""Lot ménage des outils (ordre 2026-10-09-0820) : banc éclaireur C14 (go de Matteo 11956, plafond 0,30 USD) et grand
rebanc C15 (go à venir). Le lanceur du rebanc B16/B17 (`../2026-10-08-b16-b17-rebanc/jouer.py`), inchangé, avec ce
dossier pour les sorties et deux plans. Critères écrits et commités avant : `docs/couverture/menage/CRITERE-menage.md`.

    railway run -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api \\
        env ORIENTIA_BASE_C_PATH=data/processed/base_etape_c.sqlite \\
        ../OrientIA/.venv/bin/python results/demo/2026-10-09-menage-eclaireur/jouer.py --version v2i --plan menage_e \\
        --prefixe eclaireur_menage --passes 1 --plafond 0.30
"""
import importlib.util
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("jouer_b16b17", ICI.parent / "2026-10-08-b16-b17-rebanc/jouer.py")
B = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(B)
B.J.ICI = ICI
# Questions neuves du lot (C14), écrites avant le banc. E1 = témoin de prod du 09/10 (M3) ; E4 = C9 M1 (B34).
NEUVES = [
    ("E1", ["Il y a un BTS en services numériques aux organisations ?"]),
    ("E2", ["Le BTS cybersécurité, ça mène à quels métiers ?"]),
    ("E3", ["Combien y a-t-il de BTS CIEL en France ?"]),
    ("E4", ["Le certificat de spécialisation cybersécurité, ça mène à quels métiers ?"]),
]
B.J.PLANS["menage_e"] = list(NEUVES)
B.J.PLANS["menage"] = B.J.PLANS["b16b17"] + NEUVES      # C15, grand rebanc : go à venir

if __name__ == "__main__":
    sys.exit(B.J.main())
