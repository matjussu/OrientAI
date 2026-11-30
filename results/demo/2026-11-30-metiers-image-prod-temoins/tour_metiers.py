"""Témoin discriminant du correctif métiers en prod (ordre 2026-11-30-1855) : un tour réel, la question du banc vérité.

« avant » se joue sur la prod actuelle (5948278ef695) avant la fusion : attendu ROUGE, le tour finit en événement
`error` (relevé de Claudette 2 le 30/11 vers 18h45 : FileNotFoundError sur inclusion.csv, code INTERNAL, après 4 s).
« apres » se joue une fois le déploiement en ligne (cc1b698171e1) : attendu VERT.

Critère, réécrit après le 1er tour « avant » du 30/11 (trace `avant_tour_metiers_q1_mention.json`) : le critère d'abord
écrit (un identifiant `m-…` dans le texte ou les sources) était faux des deux côtés, le rendu ne garde pas ces
identifiants ; et ce tour, sur la question du banc, n'avait appelé `metiers` que par mention, chemin qui ne plante pas.
Le défaut est sur l'appel PAR IDENTIFIANT. Verdict, lu dans `done.metiers.appels` (arguments réels des appels) :
- VERT : un `done`, aucun événement `error`, et au moins un appel `metiers` avec `id` ;
- ROUGE : un événement `error`, ou pas de `done` ;
- NON MESURÉ : `done` sans aucun appel `metiers` par `id` (le chemin en défaut n'a pas été pris ; jamais vert).
La question nomme la fiche (psup:20780) pour orienter le modèle vers l'appel par identifiant.

Plafond 0,30 USD pour les deux phases ensemble (cumul lu dans `cumul.json`) ; arrêt avant le tour si le cumul plus le
majorant le dépasse, ou si /health n'a pas l'empreinte attendue de la phase. La clé vient de `railway run`, jamais
affichée :

    railway run -p <projet> -e production -s orientia-api -- <venv>/bin/python -I tour_metiers.py <avant|apres>
"""
from __future__ import annotations

import json
import os
import sys
import time
import uuid
from pathlib import Path

DEPOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(DEPOT))
ICI = Path(__file__).resolve().parent
URL = "https://orientia-api-production.up.railway.app"
PLAFOND_USD = 0.30
MAJORANT_USD = 0.12
QUESTION = ("Le BTS CIEL option A informatique et réseaux en distanciel (psup:20780), ça mène à quels métiers ? "
            "Prends cette fiche précise.")
COMMUN = {"version": "v2w", "base_sha_fichier": "9956b97769a3", "prompt_fichier_sha": "b76f2e49189e",
          "corpus_sha": "1c66a8112920"}
ATTENDU = {"avant": {**COMMUN, "src_v2_sha": "5948278ef695"}, "apres": {**COMMUN, "src_v2_sha": "cc1b698171e1"}}


def main() -> int:
    import httpx

    from scripts.prod.fumee_v2 import lire_flux
    phase = sys.argv[1]
    assert phase in ATTENDU, phase
    cle = os.environ.get("ORIENTIA_API_KEY")
    if not cle:
        print("ORIENTIA_API_KEY absente")
        return 1
    cumul_f = ICI / "cumul.json"
    cumul = json.loads(cumul_f.read_text())["total_usd"] if cumul_f.exists() else 0.0
    with httpx.Client() as client:
        v2 = client.get(f"{URL}/health", timeout=30).json().get("v2") or {}
        ecarts = {k: v2.get(k) for k, v in ATTENDU[phase].items() if v2.get(k) != v}
        if ecarts or cumul + MAJORANT_USD > PLAFOND_USD:
            print(f"ARRÊT avant le tour : écarts {ecarts}, cumul {cumul:.6f} USD")
            return 1
        res = lire_flux(client, URL, cle, QUESTION, f"prod-metiers-image-{phase}-{uuid.uuid4().hex[:8]}", [])
    ev = res.get("evenements") or []
    fin = next((e for e in reversed(ev) if e.get("type") == "done"), {})
    erreurs = [e for e in ev if e.get("type") == "error"]
    texte = "".join(e.get("content") or "" for e in ev if e.get("type") == "token")
    ids = [s.get("id") or "" for e in ev if e.get("type") == "sources" for s in e.get("sources") or []]
    appels = (fin.get("metiers") or {}).get("appels") or []
    par_id = [a.get("arguments") for a in appels if (a.get("arguments") or {}).get("id")]
    if erreurs or not fin or res.get("statut") != 200:
        verdict = "ROUGE"
    else:
        verdict = "VERT" if par_id else "NON MESURÉ"
    vert = verdict == "VERT"
    metiers = (fin.get("metiers") or {}).get("metiers_rendus") or []
    cout = fin.get("cout_usd") if fin else None
    cumul += cout if cout is not None else MAJORANT_USD     # sans `done`, le majorant est compté
    sortie = {"phase": phase, "date": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "question": QUESTION,
              "health_v2": v2, "statut": res.get("statut"), "latence_s": res.get("latence_s"), "verdict": verdict,
              "appels_metiers": [a.get("arguments") for a in appels],
              "erreurs": erreurs, "metiers_cites": metiers, "cout_usd": cout, "sources": ids, "reponse": texte,
              "evenements": ev}
    (ICI / f"{phase}_tour_metiers.json").write_text(json.dumps(sortie, ensure_ascii=False, indent=1), encoding="utf-8")
    cumul_f.write_text(json.dumps({"total_usd": round(cumul, 6)}))
    print(f"{phase} : statut {res.get('statut')} {res.get('latence_s')} s ; done {bool(fin)} ; erreurs "
          f"{[(e.get('code'), (e.get('error') or '')[:120]) for e in erreurs]} ; métiers cités {len(metiers)} ; "
          f"appels metiers {[a.get('arguments') for a in appels]} ; {cout} USD ; cumul {cumul:.6f} USD ; {verdict}")
    return 0 if vert else 1


if __name__ == "__main__":
    sys.exit(main())
