"""Retour arrière Railway du lot 2 (docs/prod/GESTES-lot2.md, G4) : rollback vers un déploiement précis par l'API GraphQL.

Un rollback Railway remet l'image ET les variables du déploiement visé, sans reconstruction
(https://docs.railway.com/deployments/deployment-actions). La CLI ne sait pas viser un déploiement précis
(`railway redeploy` ne prend que le dernier), d'où la mutation `deploymentRollback(id)`
(https://docs.railway.com/integrations/api/manage-deployments), point d'accès https://backboard.railway.com/graphql/v2.

Jeton : celui de la CLI (`~/.railway/config.json`), jamais affiché. Lancer `railway whoami` juste avant, pour que la
CLI le renouvelle (durée de vie mesurée le 28/09 : environ une heure).

Usage : python scripts/prod/rollback_railway.py [--deploiement <id>]              lecture seule : état et canRollback
        python scripts/prod/rollback_railway.py [--deploiement <id>] --executer   déclenche le rollback
Cible par défaut : 2dc97da8, image du 10/09 (v1 601adcee86b9), prouvée par son journal de démarrage.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request

API = "https://backboard.railway.com/graphql/v2"
CIBLE = "2dc97da8-55b9-4e37-b7c9-736ac71f33be"


def appeler(requete: str) -> dict:
    jeton = json.load(open(os.path.expanduser("~/.railway/config.json")))["user"]["accessToken"]
    req = urllib.request.Request(API, data=json.dumps({"query": requete}).encode(), headers={
        "Content-Type": "application/json", "Authorization": f"Bearer {jeton}",
        # Sans User-Agent explicite, Cloudflare rend 403 (code 1010), mesuré le 28/09.
        "User-Agent": "railwayapp-cli/5.62.1"})
    try:
        return json.loads(urllib.request.urlopen(req, timeout=30).read())
    except urllib.error.HTTPError as e:
        return {"erreur_http": e.code, "corps": e.read().decode("utf-8", "replace")[:300]}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--deploiement", default=CIBLE)
    ap.add_argument("--executer", action="store_true")
    a = ap.parse_args(argv)
    etat = appeler(f'query {{ deployment(id: "{a.deploiement}") {{ id status canRollback createdAt }} }}')
    print("cible :", json.dumps(etat, ensure_ascii=False))
    d = (etat.get("data") or {}).get("deployment") or {}
    if not d.get("canRollback"):
        print("ROLLBACK IMPOSSIBLE : canRollback n'est pas vrai (ou illisible). Ne rien faire, prévenir Jarvis.")
        return 1
    if not a.executer:
        print("lecture seule : relancer avec --executer pour déclencher le rollback")
        return 0
    r = appeler(f'mutation {{ deploymentRollback(id: "{a.deploiement}") }}')
    print("rollback :", json.dumps(r, ensure_ascii=False))
    return 0 if "errors" not in r and "erreur_http" not in r else 1


if __name__ == "__main__":
    sys.exit(main())
