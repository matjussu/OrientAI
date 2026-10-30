"""Recette v2t, R1 : éclaireur Dauphine (REGLE.md de ce dossier, section 2 ; règle validée par Jarvis le 30/10, go de
R1, plafond 3,00 USD, Mistral). Le lanceur de l'éclaireur P1 (`results/demo/2026-10-28-p1-eclaireur/jouer.py`), comme la
recette P2 (`results/multiversion/2026-10-29_recette_v2s/jouer_neuves.py`), avec ce dossier pour les sorties : version
v2t, base attendue lue dans ATTENDU_V2T (jamais tapée : 2c614d46a01f au premier passage, celle des correctifs
de R1 au rejeu), réserve 0,42 USD par tour, contrôle d'artefacts après le 1er tour (13779). Les
12 questions sont lues dans le tableau de la section 2 de la règle (colonne « Question »), jamais retapées.

Commande, depuis ce worktree, clé Mistral lue dans le .env local et passée à la seule commande (pas de railway run,
décision de Jarvis du 30/10) :

    MISTRAL_API_KEY=... ORIENTIA_CERVEAU=mistral ORIENTIA_BASE_C_PATH=$PWD/data/processed/base_etape_c.sqlite \\
        ORIENTIA_V2_VERSION=v2t ORIENTIA_DATE_FIGEE=2026-10-13 \\
        python results/multiversion/2026-10-30_recette_v2t/jouer_r1.py --version v2t --plan r1_dauphine \\
        --prefixe r1_dauphine --passes 1 --plafond 3.00

Rejeu après les correctifs de R1 (go de Jarvis du 30/10, plafond restant 2,40) : `--prefixe r1bis_dauphine --plafond 2.40`,
pour ne pas écraser les artefacts du premier passage.
"""
import importlib.util
import re
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
sys.path.insert(0, str(RACINE))
_s = importlib.util.spec_from_file_location("eclaireur_p1", RACINE / "results/demo/2026-10-28-p1-eclaireur/jouer.py")
P = importlib.util.module_from_spec(_s)
_s.loader.exec_module(P)
J = P.J
J.ICI = ICI
J.VERSIONS = ("v2t",)
from src.api.v2 import ATTENDU_V2T  # noqa: E402

J.BASE_ATTENDUE = ATTENDU_V2T["base_sha256"][:12]
J.MARGE_TOUR_USD = 0.42

from src.eval.multiversion import artefacts  # noqa: E402

artefacts.brancher(J)


def questions() -> list[tuple[str, list[str]]]:
    regle = (ICI / "REGLE.md").read_text(encoding="utf-8")
    section = regle.split("## 2. R1", 1)[1].split("\n## ", 1)[0]
    out = [(m.group(1), [m.group(2).strip()]) for m in re.finditer(r"^\| (Q\d+) \| (.+?) \| .+\|$", section, re.M)]
    if [q for q, _ in out] != [f"Q{i}" for i in range(1, 13)]:
        raise SystemExit(f"questions lues : {[q for q, _ in out]} ; Q1 à Q12 attendues")
    return out


J.PLANS["r1_dauphine"] = questions()

if __name__ == "__main__":
    refus = P.E.temoin_cerveau()
    if refus:
        print(refus)
        sys.exit(1)
    sys.exit(J.main())
