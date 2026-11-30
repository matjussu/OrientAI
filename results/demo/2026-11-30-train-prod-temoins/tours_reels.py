"""Trois tours réels en prod après le déploiement du train du 01/12 (ordre 2026-11-30-1300, plafond 0,50 USD).

Un tour par changement visible, critère sur la réponse ENTIÈRE (texte et sources), discriminance écrite à côté :
- b722_liste : la plus grande formation (psup:9328, Paris Cité, 200 places) sort 1re sous l'ordre par places ; dans la
  liste servie avant (ids), elle n'est pas parmi les 20 montrées (`avant_liste_b722_b733.json`, relevé le 30/11 à 13h14).
- b763_emlyon : `trouver_formation` « emlyon Global BBA » rend psup:26203 en tête sur le train (local, base neuve) ;
  avant, il rendait le Global BBA d'Audencia et aucune fiche d'emlyon (`avant_trouver_b763.json`).
- b733_homonymes : les deux Global BBA d'emlyon (Campus de Lyon psup:26203, Parcours Talents distanciel psup:31992)
  portaient avant le même nom, marqués « rien ici ne les distingue » ; le train les sépare par leur nom Parcoursup.

Lancé par `railway run ... -- <venv du worktree du train> -I tours_reels.py` depuis ce dossier ; aucune clé affichée.
Arrêt avant un tour si /health n'a pas les empreintes du train ou si total + majorant dépasse le plafond ; arrêt au
premier rouge.
"""
from __future__ import annotations

import json
import os
import sys
import time
import uuid
from pathlib import Path

TRAIN = Path("/home/matteo_linux/projets/clairiere/worktrees/moteur-train")
sys.path.insert(0, str(TRAIN))
ICI = Path(__file__).resolve().parent
URL = "https://orientia-api-production.up.railway.app"
PLAFOND_USD = 0.50
MAJORANT_USD = 0.15
ATTENDU = {"version": "v2w", "src_v2_sha": "5948278ef695", "base_sha_fichier": "9956b97769a3",
           "base_empreinte": "fa27712ecab1", "prompt_fichier_sha": "b76f2e49189e", "corpus_sha": "1c66a8112920"}

TOURS = [
    ("b722_liste", "Je cherche une licence LLCER anglais à Paris : tu peux me montrer les formations possibles ?",
     lambda texte, ids: "psup:9328" in ids, "psup:9328 dans les sources"),
    ("b763_emlyon", "Le Global BBA d'emlyon, c'est combien de places sur Parcoursup et quel taux d'accès ?",
     lambda texte, ids: "psup:26203" in ids or "psup:31992" in ids, "psup:26203 ou psup:31992 dans les sources"),
    ("b733_homonymes", "Chez emlyon, quelle différence entre le Global BBA sur le campus de Lyon et le Global BBA "
                       "Parcours Talents à distance ? Donne les places de chacun.",
     lambda texte, ids: "psup:26203" in ids and "psup:31992" in ids
     and "rien ici ne les distingue" not in texte, "26203 ET 31992 dans les sources, sans « rien ici ne les distingue »"),
]


def main() -> int:
    import httpx

    from scripts.prod.fumee_v2 import lire_flux
    cle = os.environ.get("ORIENTIA_API_KEY")
    if not cle:
        print("ORIENTIA_API_KEY absente")
        return 1
    out = {"debut": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "plafond_usd": PLAFOND_USD, "tours": []}
    total, rouge = 0.0, False
    with httpx.Client() as client:
        for nom, question, critere, libelle in TOURS:
            v2 = client.get(f"{URL}/health", timeout=30).json().get("v2") or {}
            ecarts = {k: v2.get(k) for k, v in ATTENDU.items() if v2.get(k) != v}
            if ecarts or total + MAJORANT_USD > PLAFOND_USD:
                out["arret"] = f"arrêt avant {nom} : écarts {ecarts}, total {total:.6f}"
                print(out["arret"])
                rouge = True
                break
            cid = f"prod-train-1201-{nom}-{uuid.uuid4().hex[:8]}"
            res = lire_flux(client, URL, cle, question, cid, [])
            ev = res.get("evenements") or []
            fin = ev[-1] if ev and ev[-1].get("type") == "done" else {}
            cout = fin.get("cout_usd") if fin else MAJORANT_USD
            total += cout or 0.0
            texte = "".join(e.get("content") or "" for e in ev if e.get("type") == "token")
            ids = [s.get("id") or "" for e in ev if e.get("type") == "sources" for s in e.get("sources") or []]
            ok = res.get("statut") == 200 and bool(fin) and critere(texte, ids)
            rouge = rouge or not ok
            out["tours"].append({"nom": nom, "question": question, "critere": libelle, "vert": ok,
                                 "statut": res.get("statut"), "latence_s": res.get("latence_s"), "cout_usd": cout,
                                 "fournisseurs_cerveau": fin.get("fournisseurs_cerveau"), "version": fin.get("version"),
                                 "sources": ids, "reponse": texte, "evenements": ev})
            print(f"{nom} : statut {res.get('statut')} {res.get('latence_s')} s {cout} USD "
                  f"{'VERT' if ok else 'ROUGE'} ({libelle}) ; sources {ids[:8]}")
            if not ok:
                out["arret"] = f"arrêt au premier rouge, après {nom}"
                break
        out["health_apres"] = client.get(f"{URL}/health", timeout=30).json().get("v2")
    out.update(total_usd=round(total, 6), fin=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
    (ICI / "tours_reels.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"total {total:.6f} USD ; {'ROUGE' if rouge else 'VERT'}")
    return 1 if rouge else 0


if __name__ == "__main__":
    sys.exit(main())
