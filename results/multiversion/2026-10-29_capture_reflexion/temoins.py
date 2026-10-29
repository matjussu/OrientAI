"""Témoin de démarrage d'un bras (banc de capture, éclaireur de la voie (b)), gratuit (aucun appel de modèle) : la version est construite
comme par le lanceur (`demarrer()` refuse tout autre code, prompt, base), puis on écrit le fournisseur du cerveau qui
servira, l'empreinte, la date figée, les leviers posés, et si la capture du raisonnement est armée (le transport du bras
porte le drapeau, et le drapeau est posé). À lancer sous `railway run` (clés de la prod), depuis la racine du bras.
Usage : <python> results/multiversion/2026-10-29_capture_reflexion/temoins.py <version>   (ajoute une ligne à
temoins_demarrage.jsonl de ce dossier)
"""
import importlib
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, os.getcwd())
version = sys.argv[1]
from src.api import cerveau, flux_scaleway  # noqa: E402

v = importlib.import_module(f"src.eval.multiversion.versions.{version}").VERSION()
capture = getattr(flux_scaleway, "capture_raisonnement", None)
ligne = {"version": version, "racine": os.getcwd(), "choix": cerveau.choix(), "empreinte": v.empreinte(),
         "date_figee": os.environ.get("ORIENTIA_DATE_FIGEE"),
         "sabotages": {k: os.environ[k] for k in os.environ if k.startswith("ORIENTIA_SABOTAGE")},
         "capture_raisonnement": bool(capture and capture()),
         "transport": flux_scaleway.__file__,
         "sante_banc": cerveau.sante(cerveau.choix()).get("banc_raisonnement")}
with (Path(__file__).resolve().parent / "temoins_demarrage.jsonl").open("a", encoding="utf-8") as f:
    f.write(json.dumps(ligne, ensure_ascii=False) + "\n")
print(json.dumps(ligne, ensure_ascii=False))
ok = (ligne["choix"]["actif"] == "scaleway" and not ligne["choix"]["anomalie"] and not ligne["sabotages"]
      and ligne["capture_raisonnement"] and ligne["sante_banc"] is True
      and ligne["transport"].startswith(os.getcwd()))
sys.exit(0 if ok else 1)
