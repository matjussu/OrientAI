"""Ce que Mistral et Scaleway disent de nos limites : en-têtes d'une réponse à un appel minimal par modèle (quelques jetons).
Ordre 2026-11-03-1644. Les clés restent dans le processus ; seuls les en-têtes de limite sont écrits. Coût : calculé et écrit.
Lancement : .venv/bin/python docs/un_coup/large4/sondes/sonde_entetes.py
"""
import json
import pathlib
import time

import httpx

ICI = pathlib.Path(__file__).resolve().parent
env = {}
for ligne in (pathlib.Path.home() / "projets/OrientIA/.env").read_text().splitlines():
    if "=" in ligne and not ligne.startswith("#"):
        k, v = ligne.strip().split("=", 1)
        if k in ("MISTRAL_API_KEY", "SCALEWAY_API_KEY"):
            env[k] = v.strip('"')
SERVEURS = {"mistral": ("https://api.eu.mistral.ai/v1", env["MISTRAL_API_KEY"]), "scaleway": ("https://api.scaleway.ai/v1", env["SCALEWAY_API_KEY"])}
CAS = [("mistral", "mistral-large-4"), ("mistral", "zai-glm-5-3"), ("mistral", "mistral-small-2603"), ("mistral", "zai-glm-5-3-flash"), ("scaleway", "glm-5.3")]


def limites(h) -> dict:
    return {k: v for k, v in h.items() if "limit" in k.lower() or "retry" in k.lower() or k.lower() in ("x-kong-proxy-latency", "server", "x-envoy-upstream-service-time")}


out = {"quand": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "cas": []}
with httpx.Client(timeout=60) as c:
    for f, m in CAS:
        base, cle = SERVEURS[f]
        r = c.post(f"{base}/chat/completions", headers={"Authorization": f"Bearer {cle}"},
                   json={"model": m, "messages": [{"role": "user", "content": "ok"}], "max_tokens": 16})
        out["cas"].append({"fournisseur": f, "modele": m, "statut": r.status_code, "limites": limites(r.headers),
                           "modele_rendu": r.json().get("model") if r.status_code == 200 else None,
                           "usage": r.json().get("usage") if r.status_code == 200 else r.text[:200]})
    r = c.post(f"{SERVEURS['mistral'][0]}/embeddings", headers={"Authorization": f"Bearer {SERVEURS['mistral'][1]}"},
               json={"model": "mistral-embed-2312", "input": ["ok"]})
    out["cas"].append({"fournisseur": "mistral", "modele": "mistral-embed-2312", "statut": r.status_code, "limites": limites(r.headers)})
(ICI / "sonde_entetes.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
print(json.dumps(out, ensure_ascii=False, indent=1))
