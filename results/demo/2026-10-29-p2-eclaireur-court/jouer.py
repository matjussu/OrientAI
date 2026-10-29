"""Éclaireur court du train P2 (v2s) après B277 : les 5 tours rouges de K-P2f à l'éclaireur du 29/10 (S1, S3, S4, S5,
S7), une fois, chez Mistral (décision de Jarvis du 29/10, dans l'enveloppe du go de Matteo 13774 ; ~0,25 USD, plafond
0,40). Questions lues par le lanceur de l'éclaireur P2 (`../2026-10-29-p2-eclaireur/jouer.py`), jamais retapées ;
contrôle d'artefacts après le 1er tour (`src/eval/multiversion/artefacts.py`, règle de Matteo 13779).

    railway run -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api \\
        env ORIENTIA_CERVEAU=mistral ORIENTIA_BASE_C_PATH=$PWD/data/processed/base_etape_c.sqlite \\
        ORIENTIA_V2_VERSION=v2s ORIENTIA_DATE_FIGEE=2026-10-13 \\
        ../OrientIA/.venv/bin/python results/demo/2026-10-29-p2-eclaireur-court/jouer.py --version v2s \\
        --plan p2_k_p2f --prefixe eclaireur_court --passes 1 --plafond 0.40
"""
import importlib.util
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
sys.path.insert(0, str(RACINE))
_s = importlib.util.spec_from_file_location("eclaireur_p2", ICI.parent / "2026-10-29-p2-eclaireur/jouer.py")
P = importlib.util.module_from_spec(_s)
_s.loader.exec_module(P)
J = P.J
J.ICI = ICI
J.BASE_ATTENDUE = "a54f69f9a042"      # base P2 avec B276 (canonique 2384ae0c4182)
ROUGES = ("S1", "S3", "S4", "S5", "S7")
J.PLANS["p2_k_p2f"] = [(q, m) for q, m in J.PLANS["p2_eclaireur"] if q in ROUGES]
if [q for q, _ in J.PLANS["p2_k_p2f"]] != list(ROUGES):
    raise SystemExit(f"tours lus : {[q for q, _ in J.PLANS['p2_k_p2f']]}")

from src.eval.multiversion import artefacts  # noqa: E402

artefacts.brancher(J)

if __name__ == "__main__":
    refus = P.E.temoin_cerveau()
    if refus:
        print(refus)
        sys.exit(1)
    sys.exit(J.main())
