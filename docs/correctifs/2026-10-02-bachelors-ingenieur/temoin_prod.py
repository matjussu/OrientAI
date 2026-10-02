"""Témoin de prod du correctif des bachelors (ordre 2026-10-02-1910) : UN tour réel sur psup:26467 (ESILV, bachelor).

    railway run .venv/bin/python docs/correctifs/2026-10-02-bachelors-ingenieur/temoin_prod.py

Payant (un tour, plafond 0,10 USD, go de Matteo 11261). Lit `ORIENTIA_API_KEY` dans l'environnement (injectée par
`railway run`), ne l'affiche jamais. Réutilise la lecture de flux de `scripts/prod/fumee_v2.py`. Écrit
`temoin_prod.json` à côté : question, réponse, formations désignées, coût, et si le taux servi à tort (70,86 %) revient.
"""
from __future__ import annotations

import json
import os
import sys
import uuid
from pathlib import Path

import httpx

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))

from scripts.prod.fumee_v2 import lire_flux  # noqa: E402

URL = "https://orientia-api-production.up.railway.app"
QUESTION = "Quel est le taux d'insertion professionnelle du bachelor de l'ESILV à Paris La Défense ?"
PLAFOND_USD = 0.10


def main() -> int:
    cle = os.environ.get("ORIENTIA_API_KEY")
    if not cle:
        print("ORIENTIA_API_KEY absente de l'environnement")
        return 2
    with httpx.Client() as client:
        res = lire_flux(client, URL, cle, QUESTION, f"temoin-bachelors-{uuid.uuid4().hex[:8]}", [])
    ev = res.get("evenements") or []
    texte = "".join(e.get("content", "") for e in ev if e.get("type") == "token")
    formations = [f.get("id") for e in ev if e.get("type") == "formations"
                  for b in e.get("blocs", []) for f in b.get("formations", [])]
    fin = next((e for e in reversed(ev) if e.get("type") == "done"), {})
    sortie = {
        "statut_http": res.get("statut"), "latence_s": res.get("latence_s"), "question": QUESTION,
        "types_de_trames": [e.get("type") for e in ev],
        "reponse": texte,
        "cite_70_86": "70,86" in texte or "70.86" in texte,
        "formations_du_bloc": formations,
        "cout_usd": fin.get("cout_usd"),
        "garanties": fin.get("garanties"),
    }
    (Path(__file__).parent / "temoin_prod.json").write_text(json.dumps(sortie, ensure_ascii=False, indent=1) + "\n",
                                                            encoding="utf-8")
    print(json.dumps({k: v for k, v in sortie.items() if k != "reponse"}, ensure_ascii=False))
    cout = sortie["cout_usd"]
    if isinstance(cout, (int, float)) and cout > PLAFOND_USD:
        print(f"PLAFOND DÉPASSÉ : {cout} USD")
    return 0 if res.get("statut") == 200 and not sortie["cite_70_86"] else 1


if __name__ == "__main__":
    sys.exit(main())
