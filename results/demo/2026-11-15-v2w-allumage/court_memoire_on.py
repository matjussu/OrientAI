"""PROCEDURE-prod-v2w 6.3.3 : mémoire allumée, `/v2/court` usage `memoire` ne rend plus 403 ; un résumé (un appel au
petit modèle, payant) rendu ou `null`, jamais une phrase qui commence par Il, Elle, Ils ou Elles (`src/api/court.py`,
`_PRONOM`). Billet `temoin` signé comme `scripts/prod/fumee_v2.py`. Par `railway run` : aucun secret affiché ni écrit.
VERT (code 0) si 200, `texte` chaîne ou null, aucun pronom en tête de phrase."""
import json, os, re, sys, time, uuid
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import httpx
from src.api.billet import signer
URL = "https://orientia-api-production.up.railway.app"
m = int(time.time())
billet = signer({"v": 1, "tour_id": f"temoin-{uuid.uuid4().hex[:24]}", "sujet": f"temoin-{uuid.uuid4().hex[:24]}",
                 "cid": f"temoin-{uuid.uuid4().hex[:24]}", "classe": "temoin", "mode": "complet", "iat": m, "exp": m + 300})
corps = {"usage": "memoire", "messages_eleve": ["Je suis en terminale, je cherche une licence d'informatique à Lyon.",
                                                  "Et le BUT informatique, c'est mieux ?"],
         "formations": ["BUT Informatique - IUT Lyon 1", "Licence Informatique - Université Lyon 1"]}
r = httpx.post(f"{URL}/v2/court", json=corps, headers={"authorization": f"Bearer {os.environ['ORIENTIA_API_KEY']}",
                                                      "x-clairiere-billet": billet}, timeout=60)
rep = r.json() if r.headers.get("content-type", "").startswith("application/json") else {"brut": r.text[:200]}
print(json.dumps({"statut": r.status_code, "reponse": rep}, ensure_ascii=False))
texte = rep.get("texte") if isinstance(rep, dict) else None
ok = r.status_code == 200 and (texte is None or isinstance(texte, str)) and not (
    texte and re.search(r"(?:^|[.!?…]\s+)(?:Il|Elle|Ils|Elles)\b", texte))
sys.exit(0 if ok else 1)
