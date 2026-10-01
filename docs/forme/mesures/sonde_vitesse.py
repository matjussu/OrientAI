"""Sonde de vitesse de l'API avant un palier du re-banc du lot B (CONTRAT-forme-lotB, 8.1 et 8.4, N9).

Copie de la sonde de l'étape 5 (`docs/cerveau/etape5/mesures/sonde_vitesse.py`) : mêmes 10 appels, même question, même
mesure. Seuls changent le prompt (v4), le registre (celui du tag du lot B) et son plafond cumulé, passé en argument.
Dans le lot B, la sonde ne décide rien : elle se publie à côté du p90 brut, pour lire une traîne de l'API (N6, N9).
    .venv/bin/python docs/forme/mesures/sonde_vitesse.py "avant le palier 1" 3.40
"""
from __future__ import annotations

import datetime as dt
import json
import math
import statistics
import sys
import time
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
from src.eval.grille_d import texte_reponse  # noqa: E402
from src.eval.multiversion.lanceur import RESULTATS, Budget  # noqa: E402
from src.eval.multiversion.versions.v2 import _cle_mistral  # noqa: E402
from src.v2 import prompt as prompts  # noqa: E402
from src.v2.pipeline import MODELE, SERVEUR, TEMPERATURE, TIMEOUT_MS  # noqa: E402

SEUIL_MEDIANE, SEUIL_P90, APPELS = 11.3, 15.0, 10
QUESTION = "Quelles différences entre un BTS et un BUT, en quelques phrases ?"
SORTIE = Path(__file__).with_suffix(".json")
TAG = "2026-10-01_v2f"


def main(libelle: str, plafond: float) -> int:
    from mistralai.client import Mistral
    client = Mistral(api_key=_cle_mistral(), server_url=SERVEUR, timeout_ms=TIMEOUT_MS)
    msgs = [{"role": "system", "content": prompts.systeme({}, "v4")}, {"role": "user", "content": QUESTION}]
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
    cout = Budget(RESULTATS / TAG, plafonds={"mistral": plafond}).ajouter_hors_tours(
        f"sonde de vitesse ({libelle})", {MODELE: {"appels": APPELS, "entree": entree, "sortie": sortie, "non_mesures": 0}})
    ok = p90 <= SEUIL_P90
    passage = {"at": dt.datetime.now().astimezone().isoformat(timespec="seconds"), "libelle": libelle, "modele": MODELE,
               "prompt": "v4",
               "appels": appels, "mediane_s_par_k": round(med, 2), "p90_s_par_k": p90, "seuil_mediane": SEUIL_MEDIANE,
               "seuil_p90": SEUIL_P90, "repere_etape5": "sous le seuil" if ok else "au-dessus du seuil", "cout_usd": round(cout, 4)}
    hist = json.loads(SORTIE.read_text()) if SORTIE.exists() else []
    SORTIE.write_text(json.dumps(hist + [passage], ensure_ascii=False, indent=1) + "\n")
    print(json.dumps({k: passage[k] for k in passage if k != "appels"}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], float(sys.argv[2])))
