"""Contrôle positif local : les critères des témoins de prod sont-ils VRAIS sur le code du train et la base neuve ?
Lancé depuis le worktree du train (cwd), aucun modèle appelé. Appel identique à la route /v2/recherche :
`recherche.requete` puis `recherche.executer(outils, nom, args)`."""
import json, os, sys
sys.path.insert(0, os.getcwd())
os.environ.pop("ORIENTIA_SABOTAGE_V2", None)
os.environ.pop("ORIENTIA_SABOTAGE_PROD", None)
BASE = sys.argv[1]
from src.eval.couverture.acces import outils_servis
from src.api import recherche

o = outils_servis(BASE)
o.activer_memoire(); o.activer_licence_pro()
sys.path.insert(0, "/home/matteo_linux/projets/clairiere/ref/train-2026-12-01-prod")
import temoins_recherche as T

for nom, params, criteres in T.TEMOINS:
    outil, args = recherche.requete(o, list(params.items()))
    res = recherche.executer(o, outil, args)
    t = res.texte or ""
    print(nom, outil, {c: bool(f(t)) for c, f in criteres}, "ids", len(res.ids or []))
