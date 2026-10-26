"""Banc de recette v2p, banc éco (REGLE.md de ce dossier, section 1) : les 16 questions E1 à E16 de l'éclaireur du 22/10,
texte inchangé, cerveau chez Mistral. Le lanceur de l'éclaireur (`results/demo/2026-10-22-eco-eclaireur/jouer.py`),
inchangé, avec ce dossier pour les sorties et trois réglages :
- réserve de garde 0,42 USD par tour (REGLE, section 1 : décision de Matteo 13521, B92) ;
- la date du jour de la trace gardée dans chaque ligne (`date_du_jour`, point D6) ;
- témoin du cerveau AVANT tout appel : `src.api.cerveau.choix()` doit rendre `actif = mistral` sans anomalie, sinon
  refus (sans `ORIENTIA_CERVEAU=mistral`, `railway run` hérite de `scaleway` de la prod).

Commande, depuis le worktree `~/projets/OrientIA-wt-eco` :

    railway run -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api \\
        env ORIENTIA_CERVEAU=mistral ORIENTIA_BASE_C_PATH=$PWD/data/processed/base_etape_c.sqlite \\
        ORIENTIA_V2_VERSION=v2p ORIENTIA_DATE_FIGEE=2026-10-13 \\
        ../OrientIA/.venv/bin/python results/multiversion/2026-10-26_recette_v2p/jouer_eco.py --version v2p \\
        --plan recette_eco --prefixe recette_eco --passes 1 --plafond 9.00
"""
import importlib.util
import os
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("jouer_eclaireur_eco",
                                               ICI.parents[1] / "demo/2026-10-22-eco-eclaireur/jouer.py")
E = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(E)
J = E.J
J.ICI = ICI
J.MARGE_TOUR_USD = 0.42          # réserve 13521 (B92 : 0,336101 x 1,25)
J.VERSIONS = ("v2p",)            # ce code ne sert que la v2p
J.BASE_ATTENDUE = "2389eda134b9"  # base de la v2p, reconstruite avec les décisions 13521 (26/10)
J.PLANS["recette_eco"] = list(J.PLANS["eco_e"])
DATE_FIGEE = "2026-10-13"

_tour_ecl = J._v05._tour


def _tour(i, question, r, *reste):
    ligne = _tour_ecl(i, question, r, *reste)
    ligne["date_du_jour"] = (r.get("trace") or {}).get("date_du_jour")
    return ligne


J._v05._tour = _tour


def temoin_cerveau() -> str | None:
    """None si le cerveau servi est Mistral et la date figée posée ; sinon la raison du refus."""
    from src.api import cerveau
    c = cerveau.choix()
    if c["actif"] != "mistral" or c["anomalie"] or c["demande"] != "mistral":
        return f"cerveau {c} : ce banc se joue chez Mistral (REGLE, section 0)"
    if os.environ.get("ORIENTIA_DATE_FIGEE") != DATE_FIGEE:
        return f"ORIENTIA_DATE_FIGEE={os.environ.get('ORIENTIA_DATE_FIGEE')!r} au lieu de {DATE_FIGEE}"
    leviers = sorted(k for k in os.environ if k.startswith("ORIENTIA_SABOTAGE") or k == "ORIENTIA_GATES_LEVES")
    if leviers:
        return f"leviers posés : {leviers}"
    return None


if __name__ == "__main__":
    refus = temoin_cerveau()
    if refus:
        print(refus)
        sys.exit(1)
    sys.exit(J.main())
