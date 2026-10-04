"""Re-banc F3 bis : le parcours Q1 en deux messages, joué 3 fois sur la v2g (ordre 2026-10-04-1848 ; critère écrit et
commité avant le passage : docs/debouches/fil_maths/CONTRAT-F2.md, section 6.3, commit 685aa1e9).

Même requête que les bancs du 03/10 et de F3 (lire_flux de scripts/prod/fumee_v2.py), vers l'instance LOCALE v2g.
Message 1 : le texte de Q1, lu dans results/demo/2026-10-03/jouer.py ; message 2 : le texte de l'ordre.
Payant : sur go. Garde avant chaque tour : arrêt à 0,55 USD (plafond de l'ordre : 0,6). Un tour sans coût rendu compte
pour 0,20 USD.
"""
from __future__ import annotations

import importlib.util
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
ARRET_USD = 0.55
COUT_INCONNU_USD = 0.20
MESSAGE_2 = "Je suis à Lyon, en terminale générale avec maths expertes."   # texte de l'ordre 2026-10-04-1848


def messages() -> list[str]:
    spec = importlib.util.spec_from_file_location("jouer_0310", ICI.parent / "2026-10-03" / "jouer.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return [dict(m.PLAN)["Q1"][0], MESSAGE_2]


def main() -> int:
    if "prod" in URL or "railway.app" in URL:
        print("F3 bis se joue sur une instance locale, jamais sur la prod")
        return 1
    cle = os.environ.get("ORIENTIA_API_KEY")
    if not cle:
        print("ORIENTIA_API_KEY absente de l'environnement")
        return 1
    rapport = {"url": URL, "debut": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "arret_usd": ARRET_USD,
               "conversations": [], "cout_total_usd": 0.0, "arret": None}
    cumul = 0.0
    sortie = ICI / "reponses.json"
    with httpx.Client() as client:
        rapport["health_avant"] = client.get(f"{URL}/health", timeout=30).json().get("v2")
        if (rapport["health_avant"] or {}).get("version") != "v2g":
            print(f"l'instance ne sert pas la v2g : {rapport['health_avant']}")
            return 1
        for passe in range(1, PASSES + 1):
            cid = f"f3bis-p{passe}-q1-{uuid.uuid4().hex[:12]}"
            histo: list[dict] = []
            conv = {"id": f"Q1-parcours-p{passe}", "passe": passe, "conversation_id": cid, "tours": []}
            rapport["conversations"].append(conv)
            for i, question in enumerate(messages(), 1):
                if cumul >= ARRET_USD:
                    rapport["arret"] = f"garde atteinte avant passe {passe} message {i} : {cumul:.4f} USD"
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
                print(f"p{passe} m{i} {res.get('statut')} {res.get('latence_s')} s {cout} USD cumul {cumul:.4f}", flush=True)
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
