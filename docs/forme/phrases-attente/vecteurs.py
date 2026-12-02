"""Vecteurs de trames du contrat moteur-site des phrases d'attente (CONTRAT-trames.md, ordre 2026-12-02-1030).

Produits par le vrai pipeline, les vrais outils et la base servie ; seul le modèle est scripté (doublure de
tests/test_v2.py). Les trames sont celles de `src/api/v2.trame_etape`, décodées. Les vecteurs tirés de vrais tours (témoin
local `--comme-prod`, accordé par Jarvis) les remplaceront à la fin du lot.

Usage, depuis la racine du dépôt : python docs/forme/phrases-attente/vecteurs.py <dossier de sortie>
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))

from src.api.v2 import trame_etape  # noqa: E402
from src.v2.outils import Outils  # noqa: E402
from src.v2.pipeline import EtatConversation, Pipeline  # noqa: E402
from tests.test_v2 import FiltreFaux, ModeleFaux, _msg  # noqa: E402

SCENARIOS = {
    # Le modèle cherche, puis RAPPELLE un outil après l'appel qui a suivi la recherche : la ligne de rédaction posée
    # avant cet appel doit céder sa place à l'étape suivante.
    "outil-apres-redaction": [
        _msg(appels=[("chercher_formations", {"types": ["but"], "pres_de": {"commune": "Lyon", "rayon_km": 30}})]),
        _msg(appels=[("trouver_formation", {"texte": "BUT informatique Lyon 1"})]),
        _msg("Voici les BUT d'informatique autour de Lyon."),
    ],
    # Le modèle lit les suites d'une licence, puis rédige : la ligne de rédaction reste jusqu'à la réponse.
    "redaction": [
        _msg(appels=[("suites", {"mention": "Informatique"})]),
        _msg("Après une licence d'informatique, plusieurs masters te sont ouverts."),
    ],
}


def jouer(reponses, outils) -> list[dict]:
    p = Pipeline(client=ModeleFaux(reponses), outils=outils, classifieur=FiltreFaux(), conversation=True, fil=True)
    trames: list[dict] = []
    p.repondre("question", EtatConversation(), on_etape=lambda e: trames.append(
        json.loads(trame_etape(e).decode("utf-8").removeprefix("data: ").strip())))
    return trames


if __name__ == "__main__":
    sortie = Path(sys.argv[1])
    sortie.mkdir(parents=True, exist_ok=True)
    o = Outils(chemin_base=str(RACINE / "data" / "processed" / "base_etape_c.sqlite"), conversation=True, fil=True)
    for nom, reponses in SCENARIOS.items():
        t = jouer(reponses, o)
        (sortie / f"{nom}.json").write_text(json.dumps(t, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(nom, json.dumps(t, ensure_ascii=False))
