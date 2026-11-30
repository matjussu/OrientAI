"""Témoins gratuits du train du 01/12, REJOUÉS après le correctif métiers (ordre 2026-11-30-1855) : copie de
`results/demo/2026-11-30-train-prod-temoins/temoins_recherche.py`, qui écrit dans CE dossier (les traces du train restent intactes).
Ordre 2026-11-30-1300. Joué une fois sur l'ancienne prod (trace « avant »), une fois après le déploiement. Chaque critère
porte sur le texte ENTIER rendu par l'outil. La clé vient de l'environnement (`railway run`), jamais affichée.

    railway run -p <projet> -e production -s orientia-api -- python3 -I temoins_recherche.py <avant|apres>
"""
from __future__ import annotations

import json
import os
import sys
import urllib.parse
import urllib.request
from pathlib import Path

URL = "https://orientia-api-production.up.railway.app/v2/recherche"
ICI = Path(__file__).resolve().parent

EN_TETE = "Ordre de la liste : du plus grand nombre de places"
COUPEE = "liste incomplète"

TEMOINS = [
    # B722 et B733 : appel B732 du jeu de B722 (docs/couverture/b722/mesures/jeu.py), lu sur le train (RAPPORT, section 2).
    ("liste_b722_b733", {"types": "licence", "intitule_contient": "LLCER anglais", "communes": "Paris", "limite": "20"},
     [("en-tete B722", lambda t: EN_TETE in t),
      ("liste coupee annoncee", lambda t: COUPEE in t),
      ("ligne (sur Parcoursup : ...) B733", lambda t: "(sur Parcoursup :" in t)]),
    # B763 : requête de l'ordre, « emlyon Global BBA » ne rendait pas sa fiche (docs/couverture/b763/CONCEPTION.md).
    # Critère d'abord écrit « Global BBA dans le rendu » : vrai sur l'ancienne prod (Global BBA d'Audencia, psup:50576),
    # donc non discriminant ; remplacé par une même LIGNE qui porte emlyon et Global BBA.
    ("trouver_b763", {"texte": "emlyon Global BBA"},
     [("une ligne emlyon + Global BBA",
       lambda t: any("emlyon" in l.lower() and "global bba" in l.lower() for l in t.splitlines()))]),
]


def appeler(params: dict) -> dict:
    cle = os.environ["ORIENTIA_API_KEY"]
    req = urllib.request.Request(URL + "?" + urllib.parse.urlencode(params),
                                 headers={"Authorization": f"Bearer {cle}", "User-Agent": "temoins-train"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def main() -> int:
    phase = sys.argv[1]
    assert phase in ("avant", "apres"), phase
    bilan = {}
    for nom, params, criteres in TEMOINS:
        corps = appeler(params)
        texte = corps.get("texte") or ""
        (ICI / f"{phase}_{nom}.json").write_text(json.dumps(corps, ensure_ascii=False, indent=1))
        res = {c: bool(f(texte)) for c, f in criteres}
        bilan[nom] = {"base_sha_fichier": corps.get("base_sha_fichier"), "outil": corps.get("outil"),
                      "nb_ids": len(corps.get("ids") or []), "longueur_texte": len(texte), **res}
        print(nom, json.dumps(bilan[nom], ensure_ascii=False))
    (ICI / f"{phase}_bilan.json").write_text(json.dumps(bilan, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
