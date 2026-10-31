"""Recette v2t, R2 (REGLE.md de ce dossier, section 3) : banc éco, E1 à E16, texte inchangé. Le lanceur du banc éco de
la v2p (`../2026-10-26_recette_v2p/jouer_eco.py`), inchangé, comme la recette P2
(`../2026-10-29_recette_v2s/jouer_eco.py`), avec ce dossier pour les sorties, la version v2t, la base attendue lue dans
ATTENDU_V2T (jamais tapée) et le contrôle d'artefacts après le 1er tour (13779).

Commande, depuis ce worktree, clé Mistral lue dans le .env local et passée à la seule commande (pas de railway run,
décision de Jarvis du 30/10) :

    MISTRAL_API_KEY=... ORIENTIA_CERVEAU=mistral ORIENTIA_BASE_C_PATH=$PWD/data/processed/base_etape_c.sqlite \\
        ORIENTIA_V2_VERSION=v2t ORIENTIA_DATE_FIGEE=2026-10-13 \\
        python results/multiversion/2026-10-30_recette_v2t/jouer_eco.py --version v2t --plan recette_eco \\
        --prefixe recette_eco --passes 1 --plafond <plafond de l'éco>
"""
import importlib.util
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
sys.path.insert(0, str(RACINE))
_s = importlib.util.spec_from_file_location("jouer_eco_v2p", ICI.parent / "2026-10-26_recette_v2p/jouer_eco.py")
E = importlib.util.module_from_spec(_s)
_s.loader.exec_module(E)

from src.api.v2 import ATTENDU_V2T  # noqa: E402
from src.eval.multiversion import artefacts  # noqa: E402

E.J.ICI = ICI
E.J.VERSIONS = ("v2t",)
E.J.BASE_ATTENDUE = ATTENDU_V2T["base_sha256"][:12]
artefacts.brancher(E.J)

if __name__ == "__main__":
    refus = E.temoin_cerveau()
    if refus:
        print(refus)
        sys.exit(1)
    sys.exit(E.J.main())
