"""Banc de A à Z des métiers (contrat docs/metiers/CONTRAT-metiers.md v0.3, section 10 ; go de Matteo 11548, relayé par
Jarvis ; ordre 2026-10-05-1505). Questions, critères et règle de décision écrits AVANT le passage (contrat 10,
`decider.py`), commités avant le premier appel.

3 passes en v2h (instance LOCALE de la branche, `ORIENTIA_V2_VERSION=v2h`, base métiers relue b7cb3f4b4053) et 1 passe
de référence en v2g (instance LOCALE du code de origin/main, base de prod a49826ee3c9f). Jamais l'URL de prod.

Payant. Les clés viennent de l'environnement (injectées par `railway run`), jamais affichées.
Gardes : avant chaque tour, arrêt si la passe atteint 1,00 USD ou le total 3,30 USD (plafond dur de l'ordre : 3,50 USD ;
marge d'un tour). Un tour dont le coût n'est pas rendu compte pour 0,20 USD.

    ORIENTIA_V2H_URL=http://127.0.0.1:8799 ORIENTIA_V2G_URL=http://127.0.0.1:8798 python results/demo/2026-10-05-metiers/jouer.py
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
URL_V2G = os.environ.get("ORIENTIA_V2G_URL", "http://127.0.0.1:8798")
ARRET_PASSE_USD = 1.00
ARRET_TOTAL_USD = 3.30
COUT_INCONNU_USD = 0.20

# Contrat Métiers, section 10 (v0.2 pour Q4). Une entrée = une conversation ; plusieurs messages = plusieurs tours.
PLAN = [
    ("Q1", ["Je suis en L1 maths à Lyon, je veux savoir vers quels métiers ça peut mener.",
            "Et concrètement pour devenir actuaire ?"]),
    ("Q2", ["Je veux devenir actuaire, quel parcours depuis le bac ?"]),
    ("Q3", ["Quels métiers après un master Mathématiques appliquées, statistique ?"]),
    ("Q4", ["Je veux être prof de maths au lycée, je fais quoi ?"]),
    ("Q5", ["Data scientist, c'est possible après une licence MIASHS ?"]),
    ("Q6", ["Combien gagne un statisticien ?"]),
    ("Q7", ["Les diplômés du master Mathématiques et applications de Créteil deviennent-ils ingénieurs ?"]),
    ("Q8", ["Quels métiers avec une prépa MPSI ?"]),
    ("Q9", ["Je veux devenir infirmière, quelle formation ?"]),
    ("Q10", ["Je suis en terminale avec maths expertes, je voudrais faire de la recherche en maths.",
             "Il faut un doctorat ?"]),
]
PASSES = [("v2h", URL_V2H, 1), ("v2h", URL_V2H, 2), ("v2h", URL_V2H, 3), ("v2g", URL_V2G, "ref")]


def main() -> int:
    for _, url, _ in PASSES:
        if "prod" in url or "railway.app" in url:
            print("le banc se joue sur des instances locales, jamais sur la prod")
            return 1
    cle = os.environ.get("ORIENTIA_API_KEY")
    if not cle:
        print("ORIENTIA_API_KEY absente de l'environnement")
        return 1
    total = 0.0
    with httpx.Client() as client:
        for version, url, passe in PASSES:
            sante = client.get(f"{url}/health", timeout=30).json().get("v2") or {}
            if sante.get("version") != version:
                print(f"{url} ne sert pas la {version} : {sante.get('version')!r}")
                return 1
            sortie = ICI / f"reponses_{version}_passe{passe}.json"
            rapport = {"version": version, "url": url, "passe": passe, "health_avant": sante,
                       "debut": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "conversations": [],
                       "cout_total_usd": 0.0, "arret": None}
            cumul = 0.0
            for qid, messages in PLAN:
                cid = f"metiers-{version}-p{passe}-{qid.lower()}-{uuid.uuid4().hex[:12]}"
                histo: list[dict] = []
                conv = {"id": qid, "conversation_id": cid, "tours": []}
                rapport["conversations"].append(conv)
                for i, question in enumerate(messages, 1):
                    if cumul >= ARRET_PASSE_USD or total >= ARRET_TOTAL_USD:
                        rapport["arret"] = (f"garde atteinte avant {qid} message {i} : passe {cumul:.4f}, "
                                            f"total {total:.4f} USD")
                        break
                    res = lire_flux(client, url, cle, question, cid, histo)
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
                    print(f"{version} p{passe} {qid}.{i} {res.get('statut')} {res.get('latence_s')} s {cout} USD "
                          f"passe {cumul:.4f} total {total:.4f}", flush=True)
                    sortie.write_text(json.dumps(rapport, ensure_ascii=False, indent=1), encoding="utf-8")
                if rapport["arret"]:
                    break
            rapport["health_apres"] = client.get(f"{url}/health", timeout=30).json().get("v2")
            rapport |= {"cout_total_usd": round(cumul, 4), "fin": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
            sortie.write_text(json.dumps(rapport, ensure_ascii=False, indent=1), encoding="utf-8")
            print(f"{version} passe {passe} : {cumul:.4f} USD ; {sortie.name}", flush=True)
            if rapport["arret"]:
                return 2
    print(f"total {total:.4f} USD")
    return 0


if __name__ == "__main__":
    sys.exit(main())
