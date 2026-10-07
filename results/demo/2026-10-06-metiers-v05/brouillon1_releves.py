"""Relit le 1er brouillon archivé de chaque tour de la passe 1 avec le code du chemin d'import (main ou candidat)."""
import json, sys
sys.path.insert(0, "/home/matteo_linux/projets/OrientIA-wt-metiers/docs/metiers/mesures")
from effet_c5_v05 import _noter, CLES
from src.v2.outils import Outils
from src.v2.pipeline import EtatConversation, Pipeline
class F:
    def classify(self,*a,**k): raise AssertionError
o = Outils(chemin_base="/home/matteo_linux/projets/OrientIA-wt-metiers/data/processed/base_etape_c.sqlite", conversation=True, fil=True); o.activer_metiers()
p = Pipeline(client=None, outils=o, classifieur=F(), connaissance=False, conversation=True, fil=True, metiers=True)
d = json.load(open(sys.argv[1]))
out = {}
for c in d["conversations"]:
    etat = EtatConversation()
    for t in c["tours"]:
        for x in t["outils"]:
            if x.get("execute", True) and not x.get("erreur") and x["nom"] in ("metiers", "suites", "chercher_masters", "lire_fiche", "trouver_formation", "comparer", "chercher_formations"):
                try: _noter(x["nom"], o.executer(x["nom"], json.dumps(x.get("arguments") or {}), etat), etat)
                except Exception as e: pass
        b0 = (t.get("brouillons") or [""])[0]
        tr = {"outils": [], "verifications": []}
        if hasattr(p, "_substituer_r2"):           # candidat : table R2 avant les contrôles, comme le pipeline
            b0 = p._substituer_r2(b0, etat, tr)
        v = p._controler(b0, etat, [], tr)
        out[f"{c['id']}.{t['message']}"] = sorted(k for k in CLES if v.get(k))
print(json.dumps(out, ensure_ascii=False))
