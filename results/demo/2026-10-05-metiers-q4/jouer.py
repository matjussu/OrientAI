"""Requête Q4 après le correctif d'attribution v0.4 ter (Matteo 11567, relayé par Jarvis) : une fois, instance LOCALE,
plafond 0,30 USD. Pas de règle de décision : Jarvis valide sur la réponse brute et les appels d'outils.

    ORIENTIA_V2H_URL=http://127.0.0.1:8799 python results/demo/2026-10-05-metiers-q4/jouer.py

Écrit `reponse_q4.json` : /health avant et après, les événements du flux, le coût. Refuse une URL de prod, une autre
version que la v2h, ou une autre base que c44cb994d85e.
"""
from __future__ import annotations

import json
import os
import sys
import time
import uuid
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from scripts.prod.fumee_v2 import lire_flux  # noqa: E402

ICI = Path(__file__).resolve().parent
URL = os.environ.get("ORIENTIA_V2H_URL", "http://127.0.0.1:8799")
QUESTION = "Je veux être prof de maths au lycée, je fais quoi ?"


def main() -> int:
    if "prod" in URL or "railway.app" in URL:
        print("instance locale seulement")
        return 1
    cle = os.environ.get("ORIENTIA_API_KEY")
    if not cle:
        print("ORIENTIA_API_KEY absente de l'environnement")
        return 1
    with httpx.Client() as client:
        sante = client.get(f"{URL}/health", timeout=30).json().get("v2") or {}
        if sante.get("version") != "v2h" or sante.get("base_sha_fichier") != "c44cb994d85e":
            print(f"pas la v2h sur c44cb994d85e : {sante.get('version')!r} {sante.get('base_sha_fichier')!r}")
            return 1
        res = lire_flux(client, URL, cle, QUESTION, f"metiers-q4-{uuid.uuid4().hex[:12]}", [])
        ev = res.get("evenements") or []
        fin = ev[-1] if ev and ev[-1].get("type") == "done" else {}
        sortie = {"question": QUESTION, "health_avant": sante, "statut": res.get("statut"),
                  "latence_s": res.get("latence_s"), "cout_usd": fin.get("cout_usd"), "evenements": ev,
                  "health_apres": client.get(f"{URL}/health", timeout=30).json().get("v2"),
                  "fin": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    (ICI / "reponse_q4.json").write_text(json.dumps(sortie, ensure_ascii=False, indent=1), encoding="utf-8")
    print(res.get("statut"), res.get("latence_s"), "s", fin.get("cout_usd"), "USD")
    return 0


if __name__ == "__main__":
    sys.exit(main())
