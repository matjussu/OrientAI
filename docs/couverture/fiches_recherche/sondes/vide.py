import json, os, sys
sys.path.insert(0, os.getcwd())
from src.eval.couverture.acces import outils_servis
from src.v2.pipeline import EtatConversation
o = outils_servis(sys.argv[1])
args = {"domaines": ["arts"], "limite": 10, "types": ["dn_made", "dna", "ecole_art", "titre_pro"]}
for nom, etat in (("sans état", None), ("état sans message", EtatConversation())):
    r = o.executer("chercher_formations", json.dumps(args), etat)
    l = r.meta.get("ecoles_liste") or []
    print(nom, "-> 5 montrées :", [i for i in l if f"[{i}]" in r.texte], "| égales aux 5 plus petits ids :", [i for i in l if f"[{i}]" in r.texte] == sorted(l)[:5])
