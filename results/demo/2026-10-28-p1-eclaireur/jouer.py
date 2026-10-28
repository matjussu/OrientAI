"""Éclaireur du train P1 (v2r) : les 40 questions neuves des lots L1, L2 et L3, une fois, chez Mistral
(`docs/couverture/p1/REGLE-recette-p1.md`, section 2 ; go de Matteo 13687, plafond de l'éclaireur 4,00 USD).

Le lanceur du banc éco de la recette v2p (`results/multiversion/2026-10-26_recette_v2p/jouer_eco.py`), inchangé, avec ce
dossier pour les sorties et ces réglages : version v2r, base L3 (fichier 53587eaf2615), réserve 0,42 USD par tour
(13521), témoin du cerveau (Mistral) et de la date figée avant tout appel. Les questions sont lues dans les trois
fichiers de questions par script (colonne « Question » des tableaux), jamais retapées ; une seule substitution, figée
par `cibles.py` : M11, « Bordeaux » remplacé par « Angers » (aucun master MIASHS en Gironde dans la base L3).

Commande, depuis ce worktree :

    railway run -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api \\
        env ORIENTIA_CERVEAU=mistral ORIENTIA_BASE_C_PATH=$PWD/data/processed/base_etape_c.sqlite \\
        ORIENTIA_V2_VERSION=v2r ORIENTIA_DATE_FIGEE=2026-10-13 \\
        .venv/bin/python results/demo/2026-10-28-p1-eclaireur/jouer.py --version v2r \\
        --plan p1_neuves --prefixe eclaireur_p1 --passes 1 --plafond 4.00
"""
import importlib.util
import re
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
_spec = importlib.util.spec_from_file_location(
    "jouer_eco_v2p", RACINE / "results/multiversion/2026-10-26_recette_v2p/jouer_eco.py")
E = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(E)
J = E.J
J.ICI = ICI
J.VERSIONS = ("v2r",)
J.BASE_ATTENDUE = "53587eaf2615"      # base L3 (canonique d85f7f1d4d0c)
J.MARGE_TOUR_USD = 0.42

FICHIERS = ["docs/couverture/l1/QUESTIONS-recette-p1-bts.md", "docs/couverture/l2/QUESTIONS-recette-p1-masters.md",
            "docs/couverture/l3/QUESTIONS-recette-p1-l3.md"]
SUBSTITUTIONS = {"M11": ("Master MIASHS à Bordeaux", "Master MIASHS à Angers")}


def questions() -> list[tuple[str, list[str]]]:
    out = []
    for f in FICHIERS:
        for m in re.finditer(r"^\| ([TML]\d+) \| (.+?) \| .+\|$", (RACINE / f).read_text(encoding="utf-8"), re.M):
            qid, texte = m.group(1), m.group(2).strip()
            if qid in SUBSTITUTIONS:
                avant, apres = SUBSTITUTIONS[qid]
                if texte != avant:
                    raise SystemExit(f"{qid} : texte inattendu {texte!r}")
                texte = apres
            out.append((qid, [texte]))
    ids = [q for q, _ in out]
    if len(out) != 40 or len(set(ids)) != 40:
        raise SystemExit(f"{len(out)} questions lues ({len(set(ids))} distinctes), 40 attendues")
    return out


J.PLANS["p1_neuves"] = questions()

if __name__ == "__main__":
    refus = E.temoin_cerveau()
    if refus:
        print(refus)
        sys.exit(1)
    sys.exit(J.main())
