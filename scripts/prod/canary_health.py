"""Canary de la prod (ordre 2026-09-28-1525, lot 1 ; CONTRAT-prod, section 6) : GET /health, sans clé, sans appel payant.

Rouge (code 1) si : la prod ne répond pas 200 ; `ok` ou `pipeline_loaded` est faux ; une empreinte du v1 diffère de
`docs/prod/empreintes_attendues.json` ; le bloc v2 attendu n'est pas null et une de ses valeurs diffère (ou le bloc
manque) ; le fichier d'empreintes est absent ou illisible (canary non armé = rouge, jamais vert).

Ce que ce canary ne voit pas : une clé Mistral rejetée pendant que `/health` reste vert (panne du 15/07). Proposition au
lot 2 : un contrôle gratuit de la clé exposé par `/health` (voir docs/prod/mesures/lot1_menage_2026-09-28.md).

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
    if sante.get("ok") is not True or sante.get("pipeline_loaded") is not True:
        e.append(f"ok={sante.get('ok')} pipeline_loaded={sante.get('pipeline_loaded')}")
    v1 = attendu.get("v1") or {}
    if not v1:
        e.append("empreintes v1 absentes du fichier attendu : canary non armé")
    if v1.get("version") and sante.get("version") != v1["version"]:
        e.append(f"version {sante.get('version')} au lieu de {v1['version']}")
    prov = sante.get("provenance") or {}
    for k, v in (v1.get("provenance") or {}).items():
        if prov.get(k) != v:
            e.append(f"provenance.{k} = {prov.get(k)} au lieu de {v}")
    cle = sante.get("mistral_cle") or {}
    if cle.get("actif") and cle.get("ok") is False:
        e.append(f"clé Mistral refusée ({cle.get('statut')})")
    v2 = attendu.get("v2")
    if v2 is not None:
        servi = sante.get("v2")
        if not isinstance(servi, dict):
            e.append("bloc v2 attendu, absent de /health")
        else:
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
