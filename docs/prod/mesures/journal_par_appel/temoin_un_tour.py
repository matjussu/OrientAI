"""Témoin de prod du journal par appel (ordre 2026-10-26-1100, `docs/prod/PROCEDURE-journal-par-appel.md`) : UNE vraie
question, puis la ligne de journal Railway de ce tour.

    cd ~/projets/OrientIA && railway run .venv/bin/python <worktree>/docs/prod/mesures/journal_par_appel/temoin_un_tour.py \
        tour --sortie <dossier>/tour.json
    railway logs --json > <dossier>/logs.jsonl     # après le tour, depuis ~/projets/OrientIA
    .venv/bin/python <worktree>/docs/prod/mesures/journal_par_appel/temoin_un_tour.py ligne <dossier>/tour.json \
        <dossier>/logs.jsonl

`tour` : mêmes gardes que `results/demo/2026-10-20-eclaireur-scaleway/temoins_prod.py` (bloc `v2` de `/health` égal aux
empreintes, cerveau Scaleway avec secours, sans anomalie ni levier), plafond PLAFOND_USD. La ligne de journal se
retrouve par l'empreinte de la conversation (`src/api/v2.py`, `empreinte_conversation`), jamais par la question.

`ligne` : VERT si la ligne du tour porte `appels` avec une entrée par appel au cerveau (autant que
`done.fournisseurs_cerveau`), des jetons sur chaque appel abouti, et un cache non nul chez Scaleway sur le tour.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import uuid
from pathlib import Path

RACINE = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(RACINE))
sys.path.insert(0, str(RACINE / "results/demo/2026-10-20-eclaireur-scaleway"))

PLAFOND_USD = 0.40
QUESTION = "la licence MIASHS à Lille, c'est sélectif ?"     # tour « ordinaire » des témoins du 20/10 (8,4 s)


def tour(sortie: Path) -> int:
    import httpx

    from scripts.prod.fumee_v2 import lire_flux
    from src.api.v2 import empreinte_conversation
    from temoins_prod import MARGE_USD, URL, ecarts_sante, verdict
    cle = os.environ.get("ORIENTIA_API_KEY")
    if not cle:
        print("ORIENTIA_API_KEY absente de l'environnement")
        return 1
    if MARGE_USD > PLAFOND_USD:
        print("marge au-delà du plafond")
        return 1
    cid = f"prod-journal-par-appel-{uuid.uuid4().hex[:8]}"
    with httpx.Client() as client:
        avant = client.get(f"{URL}/health", timeout=30).json().get("v2")
        ecarts = ecarts_sante(avant, "scaleway")
        if ecarts:
            print(f"arrêt avant le tour : {ecarts}")
            return 1
        debut = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        res = lire_flux(client, URL, cle, QUESTION, cid, [])
        apres = client.get(f"{URL}/health", timeout=30).json().get("v2")
    ev = res.get("evenements") or []
    fin = ev[-1] if ev and ev[-1].get("type") == "done" else {}
    v, motifs = verdict(ev, "scaleway")
    out = {"debut": debut, "conversation": empreinte_conversation(cid), "question": QUESTION,
           "statut": res.get("statut"), "latence_s": res.get("latence_s"), "cout_usd": fin.get("cout_usd"),
           "verdict": v, "motifs": motifs, "fournisseurs_cerveau": fin.get("fournisseurs_cerveau"),
           "health_avant": avant, "health_apres": apres, "evenements": ev}
    sortie.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{res.get('statut')} {res.get('latence_s')} s {fin.get('cout_usd')} USD {v} {motifs} ; "
          f"conversation {out['conversation']}")
    return 0 if v == "VERT" else 1


def ligne(fichier_tour: Path, logs: Path) -> int:
    t = json.loads(fichier_tour.read_text(encoding="utf-8"))
    trouvees = []
    for brut in logs.read_text(encoding="utf-8").splitlines():
        try:
            msg = json.loads(brut).get("message", "")
        except json.JSONDecodeError:
            continue
        i = msg.find("{")
        if i < 0 or '"route"' not in msg:
            continue
        try:
            x = json.loads(msg[i:])
        except json.JSONDecodeError:
            continue
        if x.get("conversation") == t["conversation"] and "latence_s" in x:
            trouvees.append(x)
    if len(trouvees) != 1:
        print(f"ROUGE : {len(trouvees)} ligne(s) de tour pour la conversation {t['conversation']}")
        return 1
    x, motifs = trouvees[0], []
    appels, attendus = x.get("appels"), t.get("fournisseurs_cerveau") or []
    if not isinstance(appels, list) or len(appels) != len(attendus) or not appels:
        motifs.append(f"appels : {None if appels is None else len(appels)} entrées pour {len(attendus)} appels")
    else:
        for i, a in enumerate(appels):
            if a.get("echec"):
                continue
            if not all(isinstance(a.get(k), int) for k in ("entree", "sortie")):
                motifs.append(f"appel {i} sans jetons : {a}")
        if not sum((a.get("cache") or 0) for a in appels if a.get("fournisseur") == "scaleway"):
            motifs.append("cache nul sur tous les appels Scaleway")
    print(json.dumps({k: x.get(k) for k in ("request_id", "latence_s", "usage", "cout_usd", "cout_facture_usd",
                                            "cerveau", "appels")}, ensure_ascii=False, indent=1))
    print("VERT" if not motifs else f"ROUGE : {motifs}")
    return 0 if not motifs else 1


def main() -> int:
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    a1 = sp.add_parser("tour")
    a1.add_argument("--sortie", required=True, type=Path)
    a2 = sp.add_parser("ligne")
    a2.add_argument("tour", type=Path)
    a2.add_argument("logs", type=Path)
    a = ap.parse_args()
    return tour(a.sortie) if a.cmd == "tour" else ligne(a.tour, a.logs)


if __name__ == "__main__":
    sys.exit(main())
