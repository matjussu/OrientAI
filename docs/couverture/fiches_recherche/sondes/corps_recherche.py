"""Corps de GET /v2/recherche (recherche de V3B-Q08) calculé hors ligne par le code du dossier courant, sans serveur,
par les fonctions de la route (src/api/recherche.py), et /health simulé avec l'empreinte du code. Usage :
python corps_recherche.py <base> <sortie recherche.json> <sortie health.json>  (cwd = racine du code à mesurer)."""
import json, os, sys
sys.path.insert(0, os.getcwd())
from pathlib import Path
from src.eval.couverture.acces import outils_servis
from src.api import recherche as rb
from src.api.v2 import sha_src_v2
o = outils_servis(sys.argv[1])
params = [("domaines", "arts"), ("types", "dn_made,dna,ecole_art,titre_pro"), ("limite", "10")]
nom, args = rb.requete(o, params)
corps = rb.corps(nom, args, rb.executer(o, nom, args))
json.dump(corps, open(sys.argv[2], "w"), ensure_ascii=False)
json.dump({"ok": True, "v2": {"src_v2_sha": sha_src_v2(Path("src/v2")), "base_sha_fichier": "6c6761484548"},
           "mistral_cle": {"actif": True}}, open(sys.argv[3], "w"))
print(nom, "ok")
