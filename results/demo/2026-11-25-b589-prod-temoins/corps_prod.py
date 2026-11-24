"""B589 : corps de /health et de GET /v2/recherche (recherche de V3B-Q08) de la prod, pour temoin_prod.py (aucun modèle
appelé). Le jeton vient de ORIENTIA_API_KEY (environnement de `railway run`), jamais écrit ni affiché."""
import json, os, sys, urllib.request
URL = "https://orientia-api-production.up.railway.app"
def get(chemin, jeton=None):
    r = urllib.request.Request(URL + chemin, headers={"Authorization": f"Bearer {jeton}"} if jeton else {})
    with urllib.request.urlopen(r, timeout=60) as f:
        return json.loads(f.read().decode("utf-8"))
out = sys.argv[1]
json.dump(get("/health"), open(f"{out}/health.json", "w"), ensure_ascii=False, indent=1)
json.dump(get("/v2/recherche?domaines=arts&types=dn_made,dna,ecole_art,titre_pro&limite=10", os.environ["ORIENTIA_API_KEY"]),
          open(f"{out}/recherche.json", "w"), ensure_ascii=False, indent=1)
print("corps enregistrés")
