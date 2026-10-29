"""Témoin de démarrage d'un bras, gratuit (aucun appel de modèle) : la version est construite comme par le lanceur
(`demarrer()` refuse tout autre code, prompt, base), puis on écrit le fournisseur du cerveau qui servira, l'empreinte,
la date figée et les leviers posés. À lancer sous `railway run` (clés de la prod), depuis la racine du bras.
Usage : <python> results/multiversion/2026-10-29_recette_lot_chiffres/temoins.py <version>   (ajoute une ligne à
temoins_demarrage.jsonl de ce dossier)
"""
import importlib
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, os.getcwd())
version = sys.argv[1]
from src.api import cerveau  # noqa: E402

v = importlib.import_module(f"src.eval.multiversion.versions.{version}").VERSION()
ligne = {"version": version, "racine": os.getcwd(), "choix": cerveau.choix(), "empreinte": v.empreinte(),
         "date_figee": os.environ.get("ORIENTIA_DATE_FIGEE"),
         "sabotages": {k: os.environ[k] for k in os.environ if k.startswith("ORIENTIA_SABOTAGE")}}
with (Path(__file__).resolve().parent / "temoins_demarrage.jsonl").open("a", encoding="utf-8") as f:
    f.write(json.dumps(ligne, ensure_ascii=False) + "\n")
print(json.dumps(ligne, ensure_ascii=False))
ok = ligne["choix"]["actif"] == "scaleway" and not ligne["choix"]["anomalie"] and not ligne["sabotages"]
sys.exit(0 if ok else 1)
