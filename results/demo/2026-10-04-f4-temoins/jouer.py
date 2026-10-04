"""Témoins réels de F4 sur la PROD (ordre 2026-10-04-2006, geste 6) : un parcours Q1 en deux messages (textes de F3 bis)
et Q3 (« Après une licence de maths, je peux faire quoi ? », banc démo du 03/10), une fois chacun, puis le critère :
- Q1, message 2 : CONTRAT-F2 6.3 tel qu'écrit pour la v2g ((a) arguments maths, (b) une formation du 69 rangée en maths,
  (c) adossés, citations et suites verts, (d) aucun appel en erreur) ;
- Q3 : 6.2 (`suites` appelé et garantie des suites verte), plus adossés et citations verts.
/health relu avant (doit dire v2g, 5433d6b5a824, a49826ee3c9f) et après. Garde : arrêt à 0,22 USD avant un tour
(plafond 0,25), un tour sans coût compte 0,20.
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

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI.parents[2]))
from scripts.prod.fumee_v2 import lire_flux  # noqa: E402

URL = "https://orientia-api-production.up.railway.app"
ARRET_USD = 0.22
ATTENDU = {"version": "v2g", "src_v2_sha": "5433d6b5a824", "base_sha_fichier": "a49826ee3c9f"}


def _module(chemin: Path, nom: str):
    spec = importlib.util.spec_from_file_location(nom, chemin)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def main() -> int:
    cle = os.environ.get("ORIENTIA_API_KEY")
    if not cle:
        print("ORIENTIA_API_KEY absente")
        return 1
    plan = [("Q1-parcours", _module(ICI.parent / "2026-10-04-f3bis" / "jouer.py", "f3bis").messages()),
            ("Q3", [dict(_module(ICI.parent / "2026-10-03" / "jouer.py", "j0310").PLAN)["Q3"][0]])]
    rapport = {"url": URL, "debut": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "conversations": [],
               "arret": None}
    cumul = 0.0
    with httpx.Client() as client:
        h = client.get(f"{URL}/health", timeout=30).json().get("v2") or {}
        rapport["health_avant"] = h
        if any(h.get(k) != v for k, v in ATTENDU.items()):
            print(f"la prod ne sert pas la v2g attendue : {h}")
            return 1
        for qid, messages in plan:
            cid = f"f4temoin-{qid.lower()}-{uuid.uuid4().hex[:12]}"
            histo, conv = [], {"id": qid, "conversation_id": cid, "tours": []}
            rapport["conversations"].append(conv)
            for i, q in enumerate(messages, 1):
                if cumul >= ARRET_USD:
                    rapport["arret"] = f"garde atteinte avant {qid} message {i} : {cumul:.4f}"
                    break
                res = lire_flux(client, URL, cle, q, cid, histo)
                ev = res.get("evenements") or []
                fin = ev[-1] if ev and ev[-1].get("type") == "done" else {}
                cumul += fin.get("cout_usd") if fin.get("cout_usd") is not None else 0.20
                texte = next((x["content"] for x in ev if x.get("type") == "token"), "")
                histo += [{"role": "user", "content": q}, {"role": "assistant", "content": texte or "."}]
                conv["tours"].append({"message": i, "question": q, "statut": res.get("statut"),
                                      "latence_client_s": res.get("latence_s"), "cout_usd": fin.get("cout_usd"),
                                      "evenements": ev})
                print(f"{qid} m{i} {res.get('statut')} {res.get('latence_s')} s {fin.get('cout_usd')} USD", flush=True)
        rapport["health_apres"] = client.get(f"{URL}/health", timeout=30).json().get("v2")
    rapport["cout_total_usd"] = round(cumul, 4)
    (ICI / "reponses.json").write_text(json.dumps(rapport, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"total {cumul:.4f} USD")
    return 0 if not rapport["arret"] else 2


if __name__ == "__main__":
    sys.exit(main())
