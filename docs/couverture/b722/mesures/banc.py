"""Rejeu gratuit des appels chercher_formations (aucun modèle). Capture l'ordre complet (ids_tous) par _bornes_ensemble."""
import json, os, sys
sys.path.insert(0, os.getcwd())
os.environ.pop("ORIENTIA_SABOTAGE_V2", None)
BASE = "/home/matteo_linux/projets/clairiere/moteur/data/processed/base_etape_c.sqlite"
from src.eval.couverture.acces import outils_servis
from src.v2.pipeline import EtatConversation
from src.v2 import outils as mo

def construire():
    o = outils_servis(BASE)
    o.activer_memoire(); o.activer_licence_pro()
    return o

CAPT = {}
_orig = mo.Outils._bornes_ensemble
def _capt(self, r, ids, appliques):
    CAPT["ids"] = list(ids)
    return _orig(self, r, ids, appliques)
mo.Outils._bornes_ensemble = _capt

def jouer(o, args, message=""):
    CAPT.clear()
    e = EtatConversation(); e.messages_eleve.append(message)
    r = o.executer("chercher_formations", json.dumps(args, ensure_ascii=False), e)
    return r, CAPT.get("ids") or list(r.ids)
