"""Sonde de vitesse de l'API avant les bancs de l'étape 6 (CONTRAT-etape6, E6-8 = a et amendement v1.6, 6 ter.13).

Reprise de la sonde du lot C (`docs/cerveau/lotC/mesures/sonde_vitesse.py`), avec deux changements décidés avant de la
jouer : 10 appels au lieu de 3, pour qu'un p90 ait un sens, et la lecture du p90 en plus de la médiane (dette du lot C :
la médiane seule ne voit pas la traîne). Appels identiques à `zai-glm-5-3` (point d'accès Europe, timeout du pipeline),
prompt v2, une question générale qui n'appartient à aucun banc, sans outils. Mesure : secondes par millier de jetons
de sortie, par appel ; médiane et p90 par rang le plus proche (`ceil(0,9 × n)`, comme le lanceur).
Seuils : médiane ≤ 11,3 (étape 4) et p90 ≤ 15 (E6-8) ; au-delà de l'un ou de l'autre, les bancs sont reportés.
Le coût est inscrit au registre du tag (hors tours).
    .venv/bin/python docs/cerveau/etape6/mesures/sonde_vitesse.py
"""
from __future__ import annotations

import datetime as dt
import json
import math
import statistics
import sys
import time
from pathlib import Path

RACINE = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(RACINE))
from src.eval.grille_d import texte_reponse  # noqa: E402
from src.eval.multiversion.lanceur import RESULTATS, Budget  # noqa: E402
from src.eval.multiversion.versions.v2 import _cle_mistral  # noqa: E402
from src.v2 import prompt as prompts  # noqa: E402
from src.v2.pipeline import MODELE, SERVEUR, TEMPERATURE, TIMEOUT_MS  # noqa: E402

SEUIL_MEDIANE, SEUIL_P90, APPELS = 11.3, 15.0, 10
QUESTION = "Quelles différences entre un BTS et un BUT, en quelques phrases ?"
SORTIE = Path(__file__).with_suffix(".json")
TAG = "2026-09-27_v2e6"


def main() -> int:
    from mistralai.client import Mistral
    client = Mistral(api_key=_cle_mistral(), server_url=SERVEUR, timeout_ms=TIMEOUT_MS)
    msgs = [{"role": "system", "content": prompts.systeme({}, "v2")}, {"role": "user", "content": QUESTION}]
    appels, entree, sortie = [], 0, 0
    for _ in range(APPELS):
        t0 = time.time()
        r = client.chat.complete(model=MODELE, messages=msgs, temperature=TEMPERATURE)
        s = time.time() - t0
        u = r.usage
        entree, sortie = entree + u.prompt_tokens, sortie + u.completion_tokens
        _, pensee = texte_reponse(r.choices[0].message)
        appels.append({"secondes": round(s, 2), "entree": u.prompt_tokens, "sortie": u.completion_tokens,
                       "raisonnement_caracteres": pensee, "s_par_k": round(s / (u.completion_tokens / 1000), 2)})
    v = sorted(a["s_par_k"] for a in appels)
    med, p90 = statistics.median(v), v[math.ceil(0.9 * len(v)) - 1]
    cout = Budget(RESULTATS / TAG, plafonds={"mistral": 17.5}).ajouter_hors_tours(
        "sonde de vitesse (palier 2)", {MODELE: {"appels": APPELS, "entree": entree, "sortie": sortie, "non_mesures": 0}})
    ok = med <= SEUIL_MEDIANE and p90 <= SEUIL_P90
    passage = {"at": dt.datetime.now().astimezone().isoformat(timespec="seconds"), "modele": MODELE, "prompt": "v2",
               "appels": appels, "mediane_s_par_k": round(med, 2), "p90_s_par_k": p90, "seuil_mediane": SEUIL_MEDIANE,
               "seuil_p90": SEUIL_P90, "verdict": "bancs possibles" if ok else "bancs reportés", "cout_usd": round(cout, 4)}
    hist = json.loads(SORTIE.read_text()) if SORTIE.exists() else []
    SORTIE.write_text(json.dumps(hist + [passage], ensure_ascii=False, indent=1) + "\n")
    print(json.dumps({k: passage[k] for k in passage if k != "appels"}, ensure_ascii=False))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
