"""PROCEDURE-prod-v2w 5.5 : en `off`, `/v2/court` usage `memoire` rend 403 MEMOIRE_COUPEE, avant tout appel au modèle
(`src/api/server.py`, `_court_memoire`). Billet de classe `temoin` (qui a droit à la mémoire, `memoire.DROITS`), signé
comme `scripts/prod/fumee_v2.py`. À lancer par `railway run` (ORIENTIA_API_KEY et CLAIRIERE_BILLET_SECRET de la prod) :
aucun secret n'est affiché ni écrit. VERT (code 0) si 403 et code MEMOIRE_COUPEE."""
import json, os, sys, time, uuid
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import httpx
from src.api.billet import signer
URL = "https://orientia-api-production.up.railway.app"
m = int(time.time())
billet = signer({"v": 1, "tour_id": f"temoin-{uuid.uuid4().hex[:24]}", "sujet": f"temoin-{uuid.uuid4().hex[:24]}",
                 "cid": f"temoin-{uuid.uuid4().hex[:24]}", "classe": "temoin", "mode": "complet", "iat": m, "exp": m + 300})
r = httpx.post(f"{URL}/v2/court", json={"usage": "memoire", "messages_eleve": ["Je cherche une licence d'informatique."]},
               headers={"authorization": f"Bearer {os.environ['ORIENTIA_API_KEY']}", "x-clairiere-billet": billet}, timeout=30)
corps = r.json() if r.headers.get("content-type", "").startswith("application/json") else {"brut": r.text[:200]}
print(json.dumps({"statut": r.status_code, "corps": corps}, ensure_ascii=False))
sys.exit(0 if r.status_code == 403 and "MEMOIRE_COUPEE" in json.dumps(corps) else 1)
