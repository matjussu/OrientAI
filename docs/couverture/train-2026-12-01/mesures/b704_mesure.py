"""B704 : phrase de borne de coût de chercher_formations et décompte SQL de l'ensemble (avec coût, privées, publiques,
statut inconnu, écoles sans prix). Code du worktree courant, base en argument."""
import json, os, sys, re
base = sys.argv[1]
sys.path.insert(0, os.getcwd())
from src.eval.couverture.acces import outils_servis
from src.v2.pipeline import EtatConversation
o = outils_servis(base); o.activer_memoire(); o.activer_licence_pro()
CAS = [("BTS SIO", {"types": ["bts"], "filieres": ["Services informatiques aux organisations"]}),
       ("licences Lyon", {"types": ["licence"], "communes": ["Lyon"]}),
       ("BUT Île-de-France", {"types": ["but"], "regions": ["Île-de-France"]})]
for nom, args in CAS:
    r = o.executer("chercher_formations", json.dumps(args, ensure_ascii=False), EtatConversation())
    ph = [p for p in r.texte.split(" ; ") if True]
    m = re.search(r"coût annuel[^;]*?\(([^)]*renseignées[^)]*)\)", r.texte)
    seg = re.search(r"coût annuel .*?renseignées[^)]*\)", r.texte)
    ids = r.meta.get("bornes")
    print(f"== {nom} {json.dumps(args, ensure_ascii=False)} : {r.meta.get('nb_resultats')} formations")
    print("   ", seg.group(0) if seg else "(pas de borne de coût)")
