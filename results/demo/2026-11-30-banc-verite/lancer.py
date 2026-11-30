"""Banc vérité du 30/11/2026 (ordre 2026-11-30-1301) : une passe des questions de `questions.json` sur la prod.

Accord de Jarvis du 30/11, reprise sur la phrase de Matteo 16135 : une passe, plafond 2,50 USD avec arrêt automatique.
Écrit d'après `results/demo/2026-11-25-b685-prod-temoins/temoins_prod_b685.py` (même lecture du flux, même coût lu dans
`done.cout_usd`).

Gardes :
- `/health` relu avant CHAQUE conversation : arrêt si `src_v2_sha` n'est pas 5948278ef695, si `base_sha_fichier` n'est
  pas 9956b97769a3, ou si le vérificateur n'est pas en observation ;
- avant chaque tour, une réserve de MAJORANT_USD : arrêt si la dépense déjà faite plus la réserve dépasse le plafond ;
- après le PREMIER tour : arrêt si l'artefact attendu manque (pas de `done`, réponse vide, pas de `cout_usd`, pas de bloc
  `verification`), sans jouer la suite.

Lancement (la clé vient des variables du service, jamais de `.env`) :
    cd ~/projets/clairiere/worktrees/moteur-verite && railway run -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c \
        -e production -s orientia-api .venv/bin/python results/demo/2026-11-30-banc-verite/lancer.py \
        results/demo/2026-11-30-banc-verite/tours.json
"""
from __future__ import annotations

import json
import re
import os
import sys
import time
import uuid
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
sys.path.insert(0, str(RACINE))

URL = "https://orientia-api-production.up.railway.app"
PLAFOND_USD = float(os.environ.get("BANC_PLAFOND_USD", "2.50"))     # rejeu du 30/11 au soir : 0,80 (Jarvis)
MAJORANT_USD = 0.15          # réserve par tour ; le 30/11, 3 tours de prod ont coûté 0,19 USD (témoins du train)
ATTENDU = {"src_v2_sha": os.environ.get("BANC_SRC_V2_SHA", "5948278ef695"), "base_sha_fichier": "9956b97769a3", "verificateur": "observation"}


def ecarts_health(v2: dict | None) -> list[str]:
    v2 = v2 or {}
    e = []
    if v2.get("ok") is not True:
        e.append(f"v2.ok {v2.get('ok')!r}")
    if v2.get("src_v2_sha") != ATTENDU["src_v2_sha"]:
        e.append(f"src_v2_sha {v2.get('src_v2_sha')!r}")
    if v2.get("base_sha_fichier") != ATTENDU["base_sha_fichier"]:
        e.append(f"base_sha_fichier {v2.get('base_sha_fichier')!r}")
    if (v2.get("verificateur") or {}).get("mode") != ATTENDU["verificateur"]:
        e.append(f"verificateur {v2.get('verificateur')!r}")
    return e


def artefact_manquant(res: dict) -> list[str]:
    if res.get("statut") != 200:
        return [f"HTTP {res.get('statut')} {res.get('corps', '')[:120]}"]
    ev = res.get("evenements") or []
    fin = ev[-1] if ev and ev[-1].get("type") == "done" else None
    m = []
    if fin is None:
        return [f"pas de done : {[e.get('type') for e in ev][-3:]}"]
    if not "".join(e.get("content") or "" for e in ev if e.get("type") == "token").strip():
        m.append("réponse vide")
    if fin.get("cout_usd") is None:
        m.append("cout_usd absent")
    if not isinstance(fin.get("verification"), dict):
        m.append("verification absente")
    return m


def main(sortie: Path) -> int:
    import httpx

    from scripts.prod.fumee_v2 import lire_flux
    cle = os.environ.get("ORIENTIA_API_KEY")
    if not cle:
        print("ORIENTIA_API_KEY absente de l'environnement")
        return 1
    questions = json.loads((ICI / os.environ.get("BANC_QUESTIONS", "questions.json")).read_text(encoding="utf-8"))
    out = {"url": URL, "debut": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "plafond_usd": PLAFOND_USD,
           "majorant_usd": MAJORANT_USD, "attendu": ATTENDU, "conversations": []}
    total, premier, arret = 0.0, True, None
    with httpx.Client() as client:
        out["health_debut"] = client.get(f"{URL}/health", timeout=30).json()
        for q in questions:
            v2 = client.get(f"{URL}/health", timeout=30).json().get("v2")
            e = ecarts_health(v2)
            if e:
                arret = f"arrêt avant {q['id']} : /health {e}"
                break
            # Rejeu : l'API n'accepte que ^[A-Za-z0-9_-]{8,64}$ (src/api/schemas.py:124) ; « C2.1 » avait été refusé.
            cid = re.sub(r"[^A-Za-z0-9_-]", "-", f"banc-verite-{q['id']}-{uuid.uuid4().hex[:8]}")[:64]
            conv = {"id": q["id"], "groupe": q["groupe"], "items": q.get("items"), "source": q.get("source"),
                    "conversation_id": cid, "tours": []}
            out["conversations"].append(conv)
            # Rejeu : historique de départ (tours déjà joués de la conversation), pour rejouer un tour dans son contexte.
            historique: list[dict] = list(q.get("historique") or [])
            for i, texte in enumerate(q["tours"]):
                if total + MAJORANT_USD > PLAFOND_USD:
                    arret = f"arrêt avant {q['id']} tour {i + 1} : plafond ({total:.4f} USD dépensés)"
                    break
                res = lire_flux(client, URL, cle, texte, cid, historique)
                ev = res.get("evenements") or []
                fin = ev[-1] if ev and ev[-1].get("type") == "done" else {}
                cout = fin.get("cout_usd")
                # Rejeu : un refus HTTP (aucun appel au modèle) ne coûte rien ; un tour servi sans cout_usd compte la
                # réserve (le modèle a pu être appelé avant une erreur).
                total += cout if cout is not None else (MAJORANT_USD if res.get("statut") == 200 else 0.0)
                reponse = "".join(x.get("content") or "" for x in ev if x.get("type") == "token")
                conv["tours"].append({"n": len(q.get("historique") or []) // 2 + i + 1, "question": texte, "statut": res.get("statut"),
                                      "latence_s": res.get("latence_s"), "cout_usd": cout, "reponse": reponse,
                                      "evenements": ev})
                print(f"{q['id']} tour {i + 1} : HTTP {res.get('statut')} {res.get('latence_s')} s {cout} USD "
                      f"(total {total:.4f})", flush=True)
                manque = artefact_manquant(res)
                if premier and manque:
                    arret = f"arrêt après le premier tour : artefact manquant {manque}"
                    break
                premier = False
                if not reponse.strip():
                    # Rejeu : une réponse vide dans l'historique est refusée (content min_length=1, schemas.py:48).
                    break
                historique += [{"role": "user", "content": texte}, {"role": "assistant", "content": reponse}]
            if arret:
                break
            sortie.write_text(json.dumps(out | {"total_usd": round(total, 6)}, ensure_ascii=False, indent=1),
                              encoding="utf-8")
        out["health_fin"] = client.get(f"{URL}/health", timeout=30).json()
    out.update(total_usd=round(total, 6), arret=arret, fin=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
    sortie.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"total {total:.6f} USD ; arrêt : {arret}")
    return 0 if not arret else 1


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1])))
