"""Sonde du repli de L3 chez Mistral (ordre 2026-10-26-1425, go de Jarvis du 26/10, plafond 0,25 USD).

Question : chez Mistral (`zai-glm-5-3`, là où le banc du lot est joué), un appel de rédaction plafonné en jetons rend-il
un texte, et `reasoning_effort` y coupe-t-il le raisonnement comme chez Scaleway (`low` = aucun raisonnement, sonde du
26/10, `_orientai-ref/vitesse-cout-2026-10-26/sondes/plafond.json`) ? Mesure du 26/09 à revoir : `none` refusé, `low`
qui AUGMENTE le raisonnement (x1,24, `docs/cerveau/etape4/CONTRAT-etape4.md`, 15.5).

Appel joué : la rédaction finale de V-INF-07.0 du banc v2l du 13/10 (`v2l__vertical.jsonl`), reconstruite depuis sa
trace : prompt v7.1, profil vide, note de date du 13/10, la question, les 7 outils exécutés et leurs textes rendus, puis
le message de fin (6 recherches atteintes) ; appel sans outils, comme le vrai (`outils_permis` faux, 12 430 jetons de
sortie le 13/10). Les appels d'outils sont regroupés en un seul message (la trace ne garde pas leur répartition).

Variantes, chacune plafonnée (`max_tokens`) pour borner la dépense : `none`, `low`, sans `reasoning_effort`.
Garde : arrêt avant un appel si le cumul plus 0,05 USD dépasse le plafond. La clé est lue dans `.env` par ce processus
seul (seule la ligne MISTRAL_API_KEY), jamais affichée.

Usage : python docs/vitesse/lot1/sondes/sonde_repli_mistral.py --env ~/projets/OrientIA/.env
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import date
from pathlib import Path

RACINE = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(RACINE))
ICI = Path(__file__).resolve().parent
PIN, POUT = 1.40, 4.40          # zai-glm-5-3, USD par million (src/eval/battery/config.py)
PLAFOND_USD = 0.25
MARGE_APPEL = 0.05


def cle(env: Path) -> str:
    for ligne in env.read_text().splitlines():
        if ligne.startswith("MISTRAL_API_KEY="):
            return ligne.split("=", 1)[1].strip().strip('"').strip("'")
    raise SystemExit("MISTRAL_API_KEY absente du fichier")


def messages() -> list[dict]:
    from src.v2 import prompt as prompts
    from src.v2.pipeline import MESSAGE_FIN
    f = RACINE / "results/multiversion/2026-10-13_recette_v2l/v2l__vertical.jsonl"
    l = next(json.loads(x) for x in f.open() if '"id": "V-INF-07"' in x and '"turn": 0' in x)
    t = l["trace"]
    systeme = f"{prompts.systeme(t['profil_avant'], 'v7.1')}\n\n{prompts.note_date(date(2026, 10, 13))}"
    faits = [o for o in t["outils"] if o.get("execute")]
    appels = [{"id": f"appel{i}", "type": "function",
               "function": {"name": o["nom"], "arguments": json.dumps(o["arguments"], ensure_ascii=False)}}
              for i, o in enumerate(faits)]
    msgs = [{"role": "system", "content": systeme}, {"role": "user", "content": l["question"]},
            {"role": "assistant", "content": "", "tool_calls": appels}]
    msgs += [{"role": "tool", "name": o["nom"], "tool_call_id": f"appel{i}", "content": o["texte"]}
             for i, o in enumerate(faits)]
    msgs.append({"role": "user", "content": MESSAGE_FIN})
    return msgs


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--env", required=True, type=Path)
    ap.add_argument("--max-tokens", type=int, default=3000)
    ap.add_argument("--sortie", type=Path, default=ICI / "repli_mistral.json")
    a = ap.parse_args()
    from mistralai.client import Mistral

    from src.eval.grille_d import texte_reponse
    from src.v2.pipeline import MODELE, SERVEUR, TEMPERATURE
    client = Mistral(api_key=cle(a.env.expanduser()), server_url=SERVEUR, timeout_ms=120_000)
    msgs = messages()
    plan = ["none", "low", None, "low", None]
    cumul, lignes = 0.0, []
    for effort in plan:
        if cumul + MARGE_APPEL > PLAFOND_USD:
            print(f"garde : {cumul:.4f} USD, arrêt avant {effort}")
            break
        kw = {"reasoning_effort": effort} if effort else {}
        t0 = time.perf_counter()
        ligne = {"reasoning_effort": effort, "max_tokens": a.max_tokens}
        try:
            r = client.chat.complete(model=MODELE, messages=msgs, temperature=TEMPERATURE, max_tokens=a.max_tokens, **kw)
            texte, pensee = texte_reponse(r.choices[0].message)
            u = r.usage
            details = getattr(u, "completion_tokens_details", None)
            ligne.update({"secondes": round(time.perf_counter() - t0, 2), "modele_rendu": r.model,
                          "fin": r.choices[0].finish_reason, "entree": u.prompt_tokens, "sortie": u.completion_tokens,
                          "details_sortie": details.model_dump() if hasattr(details, "model_dump") else details,
                          "caracteres_texte": len(texte), "caracteres_raisonnement": pensee, "debut_texte": texte[:300]})
            cout = (u.prompt_tokens * PIN + u.completion_tokens * POUT) / 1e6
        except Exception as e:  # noqa: BLE001 - un refus de l'API est une mesure
            ligne.update({"secondes": round(time.perf_counter() - t0, 2), "erreur": f"{type(e).__name__}: {e}"[:400]})
            cout = 0.0
        cumul += cout
        ligne["cout_usd"], ligne["cumul_usd"] = round(cout, 6), round(cumul, 6)
        lignes.append(ligne)
        print(json.dumps({k: v for k, v in ligne.items() if k != "debut_texte"}, ensure_ascii=False), flush=True)
    a.sortie.write_text(json.dumps({"date": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "modele": MODELE, "serveur": SERVEUR,
                                    "appel": "V-INF-07.0 v2l, rédaction finale reconstruite", "plafond_usd": PLAFOND_USD,
                                    "appels": lignes, "cumul_usd": round(cumul, 6)}, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
