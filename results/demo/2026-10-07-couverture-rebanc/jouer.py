"""Rebanc v2i des lots 1 et 2 de la couverture (ordre 2026-10-07-1611 ; go de Matteo 11787 relayé par Jarvis) : le
lanceur du 07/10 (`results/demo/2026-10-06-metiers-v06/jouer.py`), inchangé, avec deux valeurs seulement : la base
attendue (base relue fd46fb1a0ff4) et le dossier des sorties (celui-ci : les archives du 07/10 restent intactes).
Critère de non-régression écrit et commité avant : `CRITERE.md` (même dossier).

    railway run env ORIENTIA_BASE_C_PATH=data/processed/base_etape_c.sqlite \\
        python results/demo/2026-10-07-couverture-rebanc/jouer.py --version v2i --plan banc --prefixe rebanc \\
        --passes 1 2 3 --plafond-passe 0.50 --plafond 1.40 --pause-apres-premier results/demo/2026-10-07-couverture-rebanc
"""
import importlib.util
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("jouer_v06", ICI.parent / "2026-10-06-metiers-v06/jouer.py")
J = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(J)
J.ICI = ICI
J.BASE_ATTENDUE = "fd46fb1a0ff4"

if __name__ == "__main__":
    sys.exit(J.main())
