"""Rejeu de P2, T-B490 et T-B38 sur la variante b (signal de Jarvis du 01/12, 02h48 ; ordre 2026-12-01-0010), plafond 0,40 USD. Copie du lanceur de l'éclaireur du train complet : seuls changent le plafond, les questions et le préfixe des conversations. Texte d'origine :
Éclaireur du train « vérité » complet (ordre de Jarvis du 30/11, 21h40) : les tours de `questions.json` (`choisir.py`)
joués sur un serveur LOCAL lancé par `scripts/run_api.sh --comme-prod` depuis une copie `git archive` du train assemblé
par Claudette 1 (son code, feat/rendu-verite-2, feat/consigne-v12), sur la base neuve. NE SE LANCE QUE SUR LE SIGNAL DE
JARVIS, après la suite complète de Claudette 1. Copie du lanceur de l'éclaireur v12 (même lecture du flux, même coût lu
dans `done.cout_usd`) ; seules changent les empreintes attendues, passées par l'environnement parce que la base neuve
n'existe pas à l'écriture de ce fichier.

Gardes (CRITERES.md, écrites avant le premier appel) :
- `/health` local relu avant CHAQUE conversation : arrêt si version, `prompt_fichier_sha`, `src_v2_sha` ou base ne sont
  pas ceux donnés (ECLAIREUR_VERSION, ECLAIREUR_PROMPT_SHA, ECLAIREUR_SRC_V2_SHA, ECLAIREUR_BASE_SHA), ou si le
  vérificateur n'est pas en observation ;
- plafond 2,50 USD pour la passe : dépense + réserve de 0,15 USD par tour ; arrêt avant le tour qui le dépasserait ;
- après le PREMIER tour : arrêt si l'artefact attendu manque (pas de `done`, réponse vide, pas de `cout_usd`, pas de bloc
  `verification`).

Usage : ECLAIREUR_PROMPT_SHA=... ECLAIREUR_SRC_V2_SHA=... ECLAIREUR_BASE_SHA=... python lancer.py tours_train.json
"""
from __future__ import annotations

import json
import os
import re
import sys
import time
import uuid
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
sys.path.insert(0, str(RACINE))

URL = os.environ.get("ECLAIREUR_URL", "http://127.0.0.1:8011")
PLAFOND_USD = 0.40
MAJORANT_USD = 0.15
DEJA_USD = float(os.environ.get("ECLAIREUR_DEJA_USD", "0"))
ATTENDU = {"version": os.environ.get("ECLAIREUR_VERSION", "v2x"), "prompt_fichier_sha": os.environ["ECLAIREUR_PROMPT_SHA"],
           "src_v2_sha": os.environ["ECLAIREUR_SRC_V2_SHA"], "base_sha_fichier": os.environ["ECLAIREUR_BASE_SHA"],
           "verificateur": "observation"}


def ecarts_health(v2: dict | None) -> list[str]:
    v2 = v2 or {}
    e = [] if v2.get("ok") is True else [f"v2.ok {v2.get('ok')!r}"]
    for cle in ("version", "prompt_fichier_sha", "src_v2_sha", "base_sha_fichier"):
        if v2.get(cle) != ATTENDU[cle]:
            e.append(f"{cle} {v2.get(cle)!r}")
    if (v2.get("verificateur") or {}).get("mode") != ATTENDU["verificateur"]:
        e.append(f"verificateur {v2.get('verificateur')!r}")
    return e


def artefact_manquant(res: dict) -> list[str]:
    if res.get("statut") != 200:
        return [f"HTTP {res.get('statut')} {res.get('corps', '')[:120]}"]
    ev = res.get("evenements") or []
    fin = ev[-1] if ev and ev[-1].get("type") == "done" else None
    if fin is None:
        return [f"pas de done : {[e.get('type') for e in ev][-3:]}"]
    m = []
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
    questions = json.loads((ICI / "questions.json").read_text(encoding="utf-8"))
    out = {"url": URL, "debut": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "plafond_usd": PLAFOND_USD,
           "deja_usd": DEJA_USD, "majorant_usd": MAJORANT_USD, "attendu": ATTENDU, "conversations": []}
    total, premier, arret = 0.0, True, None
    with httpx.Client() as client:
        out["health_debut"] = client.get(f"{URL}/health", timeout=30).json()
        for q in questions:
            e = ecarts_health(client.get(f"{URL}/health", timeout=30).json().get("v2"))
            if e:
                arret = f"arrêt avant {q['id']} : /health {e}"
                break
            cid = re.sub(r"[^A-Za-z0-9_-]", "-", f"rejeu-variante-b-{q['id']}-{uuid.uuid4().hex[:8]}")[:64]
            conv = {"id": q["id"], "groupe": q["groupe"], "items": q.get("items"), "conversation_id": cid, "tours": []}
            out["conversations"].append(conv)
            historique: list[dict] = []
            for i, texte in enumerate(q["tours"]):
                if DEJA_USD + total + MAJORANT_USD > PLAFOND_USD:
                    arret = f"arrêt avant {q['id']} tour {i + 1} : plafond ({DEJA_USD + total:.4f} USD dépensés)"
                    break
                res = lire_flux(client, URL, "local", texte, cid, historique)
                ev = res.get("evenements") or []
                fin = ev[-1] if ev and ev[-1].get("type") == "done" else {}
                cout = fin.get("cout_usd")
                total += cout if cout is not None else (MAJORANT_USD if res.get("statut") == 200 else 0.0)
                reponse = "".join(x.get("content") or "" for x in ev if x.get("type") == "token")
                conv["tours"].append({"n": i + 1, "question": texte, "statut": res.get("statut"),
                                      "latence_s": res.get("latence_s"), "cout_usd": cout, "reponse": reponse,
                                      "evenements": ev})
                print(f"{q['id']} tour {i + 1} : HTTP {res.get('statut')} {res.get('latence_s')} s {cout} USD "
                      f"(passe {total:.4f}, cumul {DEJA_USD + total:.4f})", flush=True)
                manque = artefact_manquant(res)
                if premier and manque:
                    arret = f"arrêt après le premier tour : artefact manquant {manque}"
                    break
                premier = False
                if not reponse.strip():
                    break
                historique += [{"role": "user", "content": texte}, {"role": "assistant", "content": reponse}]
            if arret:
                break
            sortie.write_text(json.dumps(out | {"total_usd": round(total, 6)}, ensure_ascii=False, indent=1),
                              encoding="utf-8")
        out["health_fin"] = client.get(f"{URL}/health", timeout=30).json()
    out.update(total_usd=round(total, 6), arret=arret, fin=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
    sortie.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"passe {total:.6f} USD ; cumul {DEJA_USD + total:.6f} USD ; arrêt : {arret}")
    return 0 if not arret else 1


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1])))
