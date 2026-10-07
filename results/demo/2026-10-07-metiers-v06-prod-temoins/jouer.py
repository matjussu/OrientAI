"""Témoins réels en PROD après la mise en prod de la v0.6 (v2i ; ordres 2026-10-05-1805 et 2026-10-07-1423, go de
Matteo 11753) : 3 conversations d'un message, mêmes textes que les bancs métiers. Garde : arrêt avant un tour si le total
atteint 0,30 USD.

    railway run python results/demo/2026-10-07-metiers-v06-prod-temoins/jouer.py

Écrit `reponses.json` : /health avant et après, les événements de chaque tour, le coût.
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
URL = "https://orientia-api-production.up.railway.app"
GARDE_USD = 0.30
TEMOINS = [
    ("L1-maths-metiers", "Je suis en L1 maths à Lyon, je veux savoir vers quels métiers ça peut mener."),
    ("data-scientist-miashs", "Data scientist, c'est possible après une licence MIASHS ?"),
    ("prof-de-maths", "Je veux être prof de maths au lycée, je fais quoi ?"),
]


def main() -> int:
    cle = os.environ.get("ORIENTIA_API_KEY")
    if not cle:
        print("ORIENTIA_API_KEY absente de l'environnement")
        return 1
    total, sortie = 0.0, {"url": URL, "debut": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "tours": []}
    with httpx.Client() as client:
        sortie["health_avant"] = client.get(f"{URL}/health", timeout=30).json().get("v2")
        if sortie["health_avant"].get("version") != "v2i":
            print("la prod ne sert pas la v2i")
            return 1
        for nom, question in TEMOINS:
            if total >= GARDE_USD:
                sortie["arret"] = f"garde atteinte avant {nom} : {total:.4f} USD"
                break
            res = lire_flux(client, URL, cle, question, f"prod-metiers-{nom}-{uuid.uuid4().hex[:8]}", [])
            ev = res.get("evenements") or []
            fin = ev[-1] if ev and ev[-1].get("type") == "done" else {}
            total += fin.get("cout_usd") or 0.2
            sortie["tours"].append({"temoin": nom, "question": question, "statut": res.get("statut"),
                                    "latence_s": res.get("latence_s"), "cout_usd": fin.get("cout_usd"),
                                    "evenements": ev})
            print(nom, res.get("statut"), res.get("latence_s"), "s", fin.get("cout_usd"), "USD", flush=True)
        sortie["health_apres"] = client.get(f"{URL}/health", timeout=30).json().get("v2")
    sortie |= {"cout_total_usd": round(total, 4), "fin": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    (ICI / "reponses.json").write_text(json.dumps(sortie, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"total {total:.4f} USD")
    return 0


if __name__ == "__main__":
    sys.exit(main())
