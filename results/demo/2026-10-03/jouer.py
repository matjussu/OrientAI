"""Banc démo : les 10 questions de Matteo (11339) posées à la prod v2f, une passe (ordre 2026-10-03-2132).

Même requête que le front (OrientAI_Platform, src/app/api/[[...route]]/route.ts l.209-212) : POST /v2/answer/stream avec
{question, conversation_id, history (6 derniers)} et le bearer, par lire_flux de scripts/prod/fumee_v2.py. Seul ajout :
x-orientia-mesure-cout (le coût du tour dans la trame done ; src/api/v2.py l.336-341, la réponse n'en dépend pas).

Payant : à lancer une fois, sur feu vert. La clé vient de l'environnement (railway run), jamais affichée.
    cd ~/projets/OrientIA && railway run env PYTHONPATH=<worktree> .venv/bin/python <worktree>/results/demo/2026-10-03/jouer.py
Garde : avant chaque tour, arrêt si le cumul atteint 2,80 USD (plafond de l'ordre : 3 USD). Un tour dont le coût n'est
pas rendu compte pour 0,20 USD (plus que le tour le plus cher mesuré à la fumée du 28/09, 0,17).
"""
from __future__ import annotations

import json
import os
import sys
import time
import uuid
from pathlib import Path

import httpx

from scripts.prod.fumee_v2 import lire_flux

URL = "https://orientia-api-production.up.railway.app"
ICI = Path(__file__).resolve().parent
ARRET_USD = 2.80
COUT_INCONNU_USD = 0.20

# Copiées telles quelles de l'ordre (décision de Matteo 11339).
PLAN = [
    ("Q1", ["J'aime les maths, je ne sais pas quoi faire après le bac. Quelles options ?"]),
    ("Q2", ["Prépa MP ou licence de maths, qu'est-ce qui change pour la suite ?"]),
    ("Q3", ["Après une licence de maths, je peux faire quoi ?"]),
    ("Q4", ["BUT info ou licence info, et derrière ça mène à quoi ?"]),
    ("Q5", ["Je suis à Lyon, je veux faire médecine : PASS ou LAS ?"]),
    ("Q6", ["Si je rate PASS, qu'est-ce que je peux faire ?"]),
    ("Q7", ["Infirmier : comment on y entre, et après ?"]),
    ("Q8", ["Quel master info a la meilleure insertion près de Bordeaux ?"]),
    ("Q9", ["Je suis en bac pro, je peux faire un BTS informatique puis continuer ?"]),
    ("Q10", ["Je suis en terminale spé maths et physique, j'aime coder et je ne veux pas faire des études trop longues.",
             "Et ensuite, après ça ?",
             "Ça mène à quels métiers ?"]),
]


def main() -> int:
    cle = os.environ.get("ORIENTIA_API_KEY")
    if not cle:
        print("ORIENTIA_API_KEY absente de l'environnement")
        return 1
    sortie = ICI / "reponses.json"
    rapport = {"url": URL, "debut": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "arret_usd": ARRET_USD,
               "conversations": [], "cout_total_usd": 0.0, "arret": None}
    cumul = 0.0
    with httpx.Client() as client:
        rapport["health_avant"] = client.get(f"{URL}/health", timeout=30).json().get("v2")
        for qid, messages in PLAN:
            cid = f"demo-{qid.lower()}-{uuid.uuid4().hex[:12]}"
            histo: list[dict] = []
            conv = {"id": qid, "conversation_id": cid, "tours": []}
            rapport["conversations"].append(conv)
            for i, question in enumerate(messages, 1):
                if cumul >= ARRET_USD:
                    rapport["arret"] = f"garde atteinte avant {qid} message {i} : {cumul:.4f} USD"
                    break
                res = lire_flux(client, URL, cle, question, cid, histo)
                ev = res.get("evenements") or []
                fin = ev[-1] if ev and ev[-1].get("type") == "done" else {}
                cout = fin.get("cout_usd")
                cumul += cout if cout is not None else COUT_INCONNU_USD
                texte = next((x["content"] for x in ev if x.get("type") == "token"), "")
                histo += [{"role": "user", "content": question}, {"role": "assistant", "content": texte or "."}]
                conv["tours"].append({"message": i, "question": question, "statut": res.get("statut"),
                                      "latence_client_s": res.get("latence_s"), "cout_usd": cout,
                                      "evenements": ev, "corps_erreur": res.get("corps")})
                print(f"{qid}.{i} {res.get('statut')} {res.get('latence_s')} s {cout} USD cumul {cumul:.4f}", flush=True)
                sortie.write_text(json.dumps(rapport, ensure_ascii=False, indent=1), encoding="utf-8")
            if rapport["arret"]:
                break
        rapport["health_apres"] = client.get(f"{URL}/health", timeout=30).json().get("v2")
    rapport |= {"cout_total_usd": round(cumul, 4), "fin": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    sortie.write_text(json.dumps(rapport, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"total {cumul:.4f} USD ; {sortie}")
    return 0 if not rapport["arret"] else 2


if __name__ == "__main__":
    sys.exit(main())
