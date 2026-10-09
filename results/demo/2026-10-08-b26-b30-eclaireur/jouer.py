"""Banc éclaireur du lot B26/B30 (ordre 2026-10-08-1755, go de Matteo 11929, critère C8 de
`docs/couverture/outils/CRITERE-b26-b30.md`) : le lanceur du rebanc B16/B17 (`../2026-10-08-b16-b17-rebanc/jouer.py`),
inchangé, avec ce dossier pour les sorties. Plan `m1m5` limité à M1 et M2 (`--questions M1 M2`), 1 passe, préfixe neuf.

    railway run -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api \\
        env ORIENTIA_BASE_C_PATH=data/processed/base_etape_c.sqlite \\
        ../OrientIA/.venv/bin/python results/demo/2026-10-08-b26-b30-eclaireur/jouer.py --version v2i --plan m1m5 \\
        --questions M1 M2 --prefixe eclaireur_b26 --passes 1 --plafond 0.25
"""
import importlib.util
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("jouer_b16b17", ICI.parent / "2026-10-08-b16-b17-rebanc/jouer.py")
B = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(B)
B.J.ICI = ICI

if __name__ == "__main__":
    sys.exit(B.J.main())
