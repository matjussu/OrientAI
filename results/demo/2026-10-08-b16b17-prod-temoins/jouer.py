"""Témoins réels en PROD après la mise en prod de B16, B17, du correctif 1 de B23 et de la suite du rebanc (ordre
2026-10-08-1350, go de Matteo 11903, puis go direct dans la session de Claudette le 08/10) : 4 conversations d'un message
(`docs/couverture/PROCEDURE-prod-b16-b17.md`, section 5.3). Forme reprise de 2026-10-08-lot4-prod-temoins/jouer.py.
Garde : arrêt avant un tour si le total atteint 0,40 USD. Arrêt aussi si la prod ne sert pas les empreintes du lot.

    railway run python results/demo/2026-10-08-b16b17-prod-temoins/jouer.py

Écrit `reponses.json` : /health avant et après, les événements de chaque tour, le coût, et pour chacun la trame
`formations` (présente si et seulement si la désignation a gardé au moins une formation, `src/api/forme.formations`).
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
GARDE_USD = 0.40
ATTENDU = {"version": "v2i", "src_v2_sha": "1f2ad237465a", "base_sha_fichier": "943d7a1d9d2d",
           "base_empreinte": "f6caa8588d94"}
TEMOINS = [
    ("cs-cyber-metiers", "Le certificat de spécialisation cybersécurité, ça mène à quels métiers ?"),
    ("cs-sno-nature", "Le CS services numériques aux organisations, c'est un BTS ? Ça dure combien de temps ?"),
    ("ciel-a-jules-ferry", "Quelle insertion après le BTS CIEL option informatique et réseaux du lycée Jules Ferry à Versailles ?"),
    ("licences-maths-toulouse", "Quelles licences de mathématiques à Toulouse ?"),
]


def main() -> int:
    cle = os.environ.get("ORIENTIA_API_KEY")
    if not cle:
        print("ORIENTIA_API_KEY absente de l'environnement")
        return 1
    total, sortie = 0.0, {"url": URL, "debut": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "tours": []}
    with httpx.Client() as client:
        sortie["health_avant"] = client.get(f"{URL}/health", timeout=30).json().get("v2")
        ecarts = {k: sortie["health_avant"].get(k) for k, v in ATTENDU.items() if sortie["health_avant"].get(k) != v}
        if ecarts:
            print("la prod ne sert pas les empreintes du lot :", ecarts)
            return 1
        for nom, question in TEMOINS:
            if total >= GARDE_USD:
                sortie["arret"] = f"garde atteinte avant {nom} : {total:.4f} USD"
                break
            res = lire_flux(client, URL, cle, question, f"prod-b16b17-{nom}-{uuid.uuid4().hex[:8]}", [])
            ev = res.get("evenements") or []
            fin = ev[-1] if ev and ev[-1].get("type") == "done" else {}
            trame = next((e for e in ev if e.get("type") == "formations"), None)
            nb = sum(len(b.get("formations") or []) for b in (trame or {}).get("blocs") or [])
            total += fin.get("cout_usd") or 0.2
            sortie["tours"].append({"temoin": nom, "question": question, "statut": res.get("statut"),
                                    "latence_s": res.get("latence_s"), "cout_usd": fin.get("cout_usd"),
                                    "formations_designees": nb, "evenements": ev})
            print(nom, res.get("statut"), res.get("latence_s"), "s", fin.get("cout_usd"), "USD,", nb,
                  "formations désignées", flush=True)
        sortie["health_apres"] = client.get(f"{URL}/health", timeout=30).json().get("v2")
    sortie |= {"cout_total_usd": round(total, 4), "fin": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    (ICI / "reponses.json").write_text(json.dumps(sortie, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"total {total:.4f} USD")
    return 0


if __name__ == "__main__":
    sys.exit(main())
