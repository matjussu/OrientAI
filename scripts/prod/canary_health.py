"""Canary de la prod (ordre 2026-09-28-1525, lot 1 ; CONTRAT-prod, section 6) : GET /health, sans clé, sans appel payant.

Depuis le lot 3 (retrait du v1, ordre 2026-10-01-1412), il ne vérifie plus que le v2. Rouge (code 1) si : la prod ne
répond pas 200 ; `ok` est faux ; le fichier d'empreintes (`docs/prod/empreintes_attendues.json`) n'a pas de bloc v2
(canary non armé = rouge, jamais vert), est absent ou illisible ; `/health` n'a pas de bloc v2, ou une de ses valeurs
diffère du fichier ; le contrôle de la clé Mistral, actif, dit la clé refusée ; le bloc `signalements_ecriture` dit
l'écriture impossible, ou manque alors que le fichier d'empreintes l'exige (`exige_signalements_ecriture`, à lever une
fois le moteur qui le sert déployé : avant, la prod ne l'a pas).

Usage : python scripts/prod/canary_health.py [--url URL] [--attendu FICHIER]
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
ATTENDU = RACINE / "docs/prod/empreintes_attendues.json"


def ecarts(sante: dict, attendu: dict) -> list[str]:
    e = []
    if sante.get("ok") is not True:
        e.append(f"ok={sante.get('ok')}")
    cle = sante.get("mistral_cle") or {}
    if cle.get("actif") and cle.get("ok") is False:
        e.append(f"clé Mistral refusée ({cle.get('statut')})")
    ecr = sante.get("signalements_ecriture")
    if isinstance(ecr, dict) and ecr.get("ok") is not True:
        e.append(f"écriture des signalements impossible ({ecr.get('raison')})")
    elif ecr is None and attendu.get("exige_signalements_ecriture"):
        e.append("bloc signalements_ecriture attendu, absent de /health")
    v2 = attendu.get("v2") or {}
    if not v2:
        e.append("empreintes v2 absentes du fichier attendu : canary non armé")
        return e
    servi = sante.get("v2")
    if not isinstance(servi, dict):
        e.append("bloc v2 attendu, absent de /health")
        return e
    for k, v in v2.items():
        if servi.get(k) != v:
            e.append(f"v2.{k} = {servi.get(k)} au lieu de {v}")
    return e


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url")
    ap.add_argument("--attendu", default=str(ATTENDU))
    a = ap.parse_args(argv)
    try:
        attendu = json.loads(Path(a.attendu).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"ROUGE : fichier d'empreintes illisible ({exc}) : canary non armé")
        return 1
    url = (a.url or attendu.get("url") or "").rstrip("/")
    if not url:
        print("ROUGE : aucune URL : canary non armé")
        return 1
    try:
        with urllib.request.urlopen(f"{url}/health", timeout=30) as r:
            statut, corps = r.status, r.read()
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        print(f"ROUGE : {url}/health injoignable ({exc})")
        return 1
    if statut != 200:
        print(f"ROUGE : {url}/health rend {statut}")
        return 1
    try:
        sante = json.loads(corps)
    except ValueError:
        print("ROUGE : /health ne rend pas du JSON")
        return 1
    e = ecarts(sante, attendu)
    if e:
        print("ROUGE : " + " ; ".join(e))
        return 1
    print(f"VERT : {url}/health, version {sante.get('version')}, empreintes conformes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
