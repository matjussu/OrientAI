"""Re-banc F3 du fil des maths : les 10 questions du banc démo (Matteo 11339) posées à la v2g, 3 passes (ordre
2026-10-04-1729 ; règle de décision écrite avant : docs/debouches/fil_maths/CONTRAT-F2.md, section 6).

Même requête que le banc du 03/10 (results/demo/2026-10-03/jouer.py, même PLAN copié tel quel) et que le front, mais
vers une instance LOCALE de src/api servant la v2g (ORIENTIA_V2_VERSION=v2g), jamais vers la prod. Une passe =
les 10 conversations, Q10 en une seule conversation de 3 messages ; les passes sont jouées l'une après l'autre.

Payant : sur go. Les clés viennent de l'environnement (railway run), jamais affichées.
Gardes : avant chaque tour, arrêt si la passe atteint 0,95 USD ou le total 2,85 USD (plafond de l'ordre : 3 USD). Un
tour dont le coût n'est pas rendu compte pour 0,20 USD (comme le 03/10).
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

URL = os.environ.get("ORIENTIA_F3_URL", "http://127.0.0.1:8799")
ICI = Path(__file__).resolve().parent
PASSES = 3
ARRET_PASSE_USD = 0.95
ARRET_TOTAL_USD = 2.85
COUT_INCONNU_USD = 0.20


def plan() -> list:
    """Le PLAN du 03/10, lu dans son fichier (jamais recopié à la main)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("jouer_0310", ICI.parent / "2026-10-03" / "jouer.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.PLAN


def main() -> int:
    if "prod" in URL or "railway.app" in URL:
        print("F3 se joue sur une instance locale, jamais sur la prod")
        return 1
    cle = os.environ.get("ORIENTIA_API_KEY")
    if not cle:
        print("ORIENTIA_API_KEY absente de l'environnement")
        return 1
    total = 0.0
    with httpx.Client() as client:
        sante = client.get(f"{URL}/health", timeout=30).json().get("v2") or {}
        if sante.get("version") != "v2g":
            print(f"l'instance ne sert pas la v2g : {sante.get('version')!r}")
            return 1
        for passe in range(1, PASSES + 1):
            sortie = ICI / f"reponses_passe{passe}.json"
            rapport = {"url": URL, "passe": passe, "debut": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                       "arret_usd": ARRET_PASSE_USD, "conversations": [], "cout_total_usd": 0.0, "arret": None,
                       "health_avant": client.get(f"{URL}/health", timeout=30).json().get("v2")}
            cumul = 0.0
            for qid, messages in plan():
                cid = f"f3-p{passe}-{qid.lower()}-{uuid.uuid4().hex[:12]}"
                histo: list[dict] = []
                conv = {"id": qid, "conversation_id": cid, "tours": []}
                rapport["conversations"].append(conv)
                for i, question in enumerate(messages, 1):
                    if cumul >= ARRET_PASSE_USD or total >= ARRET_TOTAL_USD:
                        rapport["arret"] = f"garde atteinte avant {qid} message {i} : passe {cumul:.4f}, total {total:.4f} USD"
                        break
                    res = lire_flux(client, URL, cle, question, cid, histo)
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
                    print(f"p{passe} {qid}.{i} {res.get('statut')} {res.get('latence_s')} s {cout} USD "
                          f"passe {cumul:.4f} total {total:.4f}", flush=True)
                    sortie.write_text(json.dumps(rapport, ensure_ascii=False, indent=1), encoding="utf-8")
                if rapport["arret"]:
                    break
            rapport["health_apres"] = client.get(f"{URL}/health", timeout=30).json().get("v2")
            rapport |= {"cout_total_usd": round(cumul, 4), "fin": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
            sortie.write_text(json.dumps(rapport, ensure_ascii=False, indent=1), encoding="utf-8")
            print(f"passe {passe} : {cumul:.4f} USD ; {sortie}", flush=True)
            if rapport["arret"]:
                return 2
    print(f"total {total:.4f} USD")
    return 0


if __name__ == "__main__":
    sys.exit(main())
