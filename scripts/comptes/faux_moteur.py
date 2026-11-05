#!/usr/bin/env python3
"""Faux moteur du chantier comptes (docs/comptes/CONTRACT.md, section 9) : le VRAI serveur de `src/api`, pipeline doublé.

Billet, verrous, budget, arrêt après le filtre et avis sont le code de prod. Seuls le filtre et le cerveau sont doublés : aucun appel
payant, aucune clé lue. La question règle le scénario :

  faux:crise        crise, court-circuit        faux:mal_etre     mal-être fort, avec question
  faux:leger        mal-être léger              faux:bonjour      salutation
  faux:panne        le modèle tombe             faux:lent         le tour dure 8 s
  faux:filtre       le filtre est en panne      autre             vraie question

Usage (port 8901 par défaut) :
  CLAIRIERE_BILLET_SECRET=... CLAIRIERE_AVIS_SECRET=... CLAIRIERE_SITE_URL=http://localhost:3000 ORIENTIA_BILLET=exige \\
    ~/projets/OrientIA/.venv/bin/python scripts/comptes/faux_moteur.py

Coût doublé : 0,14 USD par tour qui passe au cerveau, de quoi voir le budget réagir (`ORIENTIA_BUDGET_JOUR_USD=1`).
"""
from __future__ import annotations

import os
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

if os.environ.get("ENV") == "prod" or os.environ.get("RAILWAY_ENVIRONMENT"):
    sys.exit("Faux moteur : refusé en prod.")
os.environ.setdefault("ORIENTIA_ETAT_DIR", str(Path(tempfile.gettempdir()) / "clairiere-faux-moteur"))
os.environ.setdefault("ORIENTIA_SIGNALEMENTS_DIR", str(Path(tempfile.gettempdir()) / "clairiere-faux-moteur"))

from src.api import server, v2 as sv2  # noqa: E402
from src.v2.conversations import Memoire  # noqa: E402
from src.v2.pipeline import PanneModele  # noqa: E402
from src.v2.routeur import Routage  # noqa: E402

REPONSE = ("Plusieurs licences d'informatique existent près de Lille, à l'université de Lille notamment.\n\n"
           "Réponse du faux moteur : aucun modèle n'a été appelé.")
SCENARIOS = {
    "faux:crise": Routage("urgent", "vital", "regex_vital", "Texte de crise du faux moteur.", "fort"),
    "faux:mal_etre": Routage("in_scope", "dévalorisation", "regex_mal_etre", None, "fort", ("faux",), "complet"),
    "faux:leger": Routage("in_scope", "fatigue", "llm", None, "leger", (), "doux"),
    "faux:bonjour": Routage("greeting", "bonjour", "regex", "Bonjour, je suis Claire, ici le faux moteur."),
    "faux:filtre": Routage("in_scope", "filtre en erreur : TimeoutError", "fallback_in_scope"),
}
NORMAL = Routage("in_scope", "formations", "llm")


class Releve:
    appels = ()

    def par_modele(self):
        return {"zai-glm-5-3": {"appels": 1, "entree": 100_000, "sortie": 0, "non_mesures": 0}}


class Client:
    def nouveau_releve(self):
        return Releve()


class Classifieur:
    def classify(self, question, history=None):
        for mot, scope in SCENARIOS.items():
            if mot in question:
                return scope
        return NORMAL


class Pipeline:
    def __init__(self):
        self.classifieur = Classifieur()

    def repondre(self, message, etat, on_etape=None):
        etat.messages_eleve.append(message)
        scope = self.classifieur.classify(message)
        filtre = {"label": scope.label, "mal_etre": scope.mal_etre, "encart": scope.encart}
        if scope.label != "in_scope":
            return {"reponse": scope.pre_written_response, "sources": [], "trace": {"court_circuit": True, "filtre": filtre}}
        if on_etape:
            on_etape({"moment": "debut", "texte": "je cherche dans le faux moteur", "n": 1, "outil": "chercher_formations"})
            time.sleep(0.4)
            on_etape({"moment": "fin", "n": 1, "trouve": 1, "texte": "1 formation"})
        if "faux:lent" in message:
            time.sleep(8)
        if "faux:panne" in message:
            e = PanneModele("panne du faux moteur")
            e.trace = {"filtre": filtre}
            raise e
        from src.v2.routeur import champ_aide, placer_aide, registre
        aide = champ_aide(scope.mal_etre, scope.encart, registre(message))
        etat.historique += [{"role": "user", "content": message}, {"role": "assistant", "content": REPONSE}]
        return {"reponse": placer_aide(REPONSE, scope.mal_etre, scope.encart, registre(message)), "aide": aide, "sources": [],
                "trace": {"court_circuit": False, "filtre": filtre, "secours": None}}


class Outils:
    par_id: dict = {}


def service() -> sv2.ServiceV2:
    pipeline = Pipeline()
    return sv2.ServiceV2(outils=Outils(), fabriquer=lambda: (Client(), pipeline), memoire=Memoire(),
                         empreinte={"src_v2_sha": "faux-moteur", "modele": "faux"})


def main() -> None:
    import uvicorn
    server.service_v2.demarrer = service
    # Titre et résumé : doublés eux aussi, sinon `/v2/court` partirait chez Mistral.
    server.courts.appeler = lambda systeme, texte, max_tokens: (f"Titre du faux moteur : {texte[:24]}", 0.0005)
    uvicorn.run(server.app, host="127.0.0.1", port=int(os.environ.get("PORT", "8901")), log_level="warning")


if __name__ == "__main__":
    main()
