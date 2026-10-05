"""Rejeu Q3 + Q4 des métiers (suite de l'ordre 2026-10-05-1805, go de Matteo 11562 relayé par Jarvis ; contrat Métiers
v0.4 bis, section 10 ter). Critères et règle écrits AVANT le passage (`decider.py`), commités avant le premier appel.

3 passes en v2h, instance LOCALE de la branche (`ORIENTIA_V2_VERSION=v2h`, base métiers c44cb994d85e : table des noms
avec les noms relus 11562). Jamais l'URL de prod. Copie du joueur du banc ciblé, seuls changent le plan, la base et
les gardes.

Payant. Les clés viennent de l'environnement (injectées par `railway run`), jamais affichées.
Gardes : avant chaque tour, arrêt si la passe atteint 0,30 USD ou le total 0,65 USD (plafond dur de l'ordre : 0,80 USD ;
marge d'un tour : le plus cher de Q3 et Q4 au banc ciblé a coûté 0,148 USD). Un tour dont le coût n'est pas rendu
compte pour 0,20 USD.

    ORIENTIA_V2H_URL=http://127.0.0.1:8799 python results/demo/2026-10-05-metiers-cible2/jouer.py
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
URL_V2H = os.environ.get("ORIENTIA_V2H_URL", "http://127.0.0.1:8799")
ARRET_PASSE_USD = 0.30
ARRET_TOTAL_USD = 0.65
COUT_INCONNU_USD = 0.20
BASE_ATTENDUE = "c44cb994d85e"

# Mêmes messages que le banc du 05/10 (contrat Métiers, section 10), questions retenues par Matteo 11562.
PLAN = [
    ("Q3", ["Quels métiers après un master Mathématiques appliquées, statistique ?"]),
    ("Q4", ["Je veux être prof de maths au lycée, je fais quoi ?"]),
]
PASSES = [1, 2, 3]


def main() -> int:
    if "prod" in URL_V2H or "railway.app" in URL_V2H:
        print("le banc se joue sur une instance locale, jamais sur la prod")
        return 1
    cle = os.environ.get("ORIENTIA_API_KEY")
    if not cle:
        print("ORIENTIA_API_KEY absente de l'environnement")
        return 1
    total = 0.0
    with httpx.Client() as client:
        for passe in PASSES:
            sante = client.get(f"{URL_V2H}/health", timeout=30).json().get("v2") or {}
            if sante.get("version") != "v2h" or sante.get("base_sha_fichier") != BASE_ATTENDUE:
                print(f"{URL_V2H} ne sert pas la v2h sur la base {BASE_ATTENDUE} : "
                      f"{sante.get('version')!r}, {sante.get('base_sha_fichier')!r}")
                return 1
            sortie = ICI / f"reponses_v2h_passe{passe}.json"
            rapport = {"version": "v2h", "url": URL_V2H, "passe": passe, "health_avant": sante,
                       "debut": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "conversations": [],
                       "cout_total_usd": 0.0, "arret": None}
            cumul = 0.0
            for qid, messages in PLAN:
                cid = f"metiers-cible2-p{passe}-{qid.lower()}-{uuid.uuid4().hex[:12]}"
                histo: list[dict] = []
                conv = {"id": qid, "conversation_id": cid, "tours": []}
                rapport["conversations"].append(conv)
                for i, question in enumerate(messages, 1):
                    if cumul >= ARRET_PASSE_USD or total >= ARRET_TOTAL_USD:
                        rapport["arret"] = (f"garde atteinte avant {qid} message {i} : passe {cumul:.4f}, "
                                            f"total {total:.4f} USD")
                        break
                    res = lire_flux(client, URL_V2H, cle, question, cid, histo)
                    ev = res.get("evenements") or []
                    fin = ev[-1] if ev and ev[-1].get("type") == "done" else {}
                    cout = fin.get("cout_usd")
                    c = cout if cout is not None else COUT_INCONNU_USD
                    cumul, total = cumul + c, total + c
                    texte = next((x["content"] for x in ev if x.get("type") == "token"), "")
                    histo += [{"role": "user", "content": question}, {"role": "assistant", "content": texte or "."}]
                    conv["tours"].append({"message": i, "question": question, "statut": res.get("statut"),
                                          "latence_client_s": res.get("latence_s"), "cout_usd": cout,
                                          "evenements": ev, "corps_erreur": res.get("corps")})
                    print(f"v2h p{passe} {qid}.{i} {res.get('statut')} {res.get('latence_s')} s {cout} USD "
                          f"passe {cumul:.4f} total {total:.4f}", flush=True)
                    sortie.write_text(json.dumps(rapport, ensure_ascii=False, indent=1), encoding="utf-8")
                if rapport["arret"]:
                    break
            rapport["health_apres"] = client.get(f"{URL_V2H}/health", timeout=30).json().get("v2")
            rapport |= {"cout_total_usd": round(cumul, 4), "fin": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
            sortie.write_text(json.dumps(rapport, ensure_ascii=False, indent=1), encoding="utf-8")
            print(f"v2h passe {passe} : {cumul:.4f} USD ; {sortie.name}", flush=True)
            if rapport["arret"]:
                return 2
    print(f"total {total:.4f} USD")
    return 0


if __name__ == "__main__":
    sys.exit(main())
