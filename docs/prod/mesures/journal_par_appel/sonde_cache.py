"""Sonde du 26/10 (ordre 2026-10-26-1100), après le témoin de prod : le 1er appel du tour rend `cache` 0 et
`cache_cree` 10 112, les 2e et 3e rendent `prompt_tokens_details` vide (cache null). Ma lecture perd-elle le champ, ou
Scaleway ne le rend-il pas ?

Même demande longue (préfixe stable d'environ 6 000 jetons), jouée deux fois en HTTP brut puis deux fois par le SDK de
la prod (Mistral SDK, server_url Scaleway), puis lue par `comptage.detail_appel`. Clés lues par nom dans .env, dans ce
processus seulement, jamais affichées.
"""
import json
import sys
import time
from pathlib import Path

import httpx

RACINE = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(RACINE))
ENV = Path(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2] != "--outil" else RACINE / ".env"

from mistralai.client import Mistral  # noqa: E402

from src.eval.multiversion.comptage import detail_appel  # noqa: E402


def cle(nom):
    for ligne in ENV.read_text().splitlines():
        if ligne.startswith(nom + "="):
            return ligne.split("=", 1)[1].strip().strip('"').strip("'")
    raise SystemExit(f"{nom} absente")


SYSTEME = "Tu es un conseiller d'orientation. " + " ".join(
    f"Règle {i} : une formation se décrit par son nom, sa ville, son établissement et son taux d'accès." for i in range(300))
MESSAGES = [{"role": "system", "content": SYSTEME}, {"role": "user", "content": "Réponds par OK."}]
SERVEUR, MODELE = "https://api.scaleway.ai", "glm-5.3"


def main(sortie):
    k = cle("SCALEWAY_API_KEY")
    out = {"date": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "appels": []}
    for i in range(2):
        h = httpx.post(f"{SERVEUR}/v1/chat/completions", timeout=60, headers={"Authorization": f"Bearer {k}"},
                       json={"model": MODELE, "temperature": 0.3, "messages": MESSAGES})
        out["appels"].append({"voie": "http", "essai": i + 1, "statut": h.status_code, "usage": h.json().get("usage")})
    sdk = Mistral(api_key=k, server_url=SERVEUR, timeout_ms=60_000)
    for i in range(2):
        r = sdk.chat.complete(model=MODELE, messages=MESSAGES, temperature=0.3)
        out["appels"].append({"voie": "sdk", "essai": i + 1, "usage": r.usage.model_dump() if r.usage else None,
                              "detail_appel": detail_appel(r)})
    del k
    Path(sortie).write_text(json.dumps(out, ensure_ascii=False, indent=2))
    print(json.dumps(out, ensure_ascii=False, indent=2))



def avec_outil(sortie):
    """Seconde sonde : la forme des appels 2 et 3 du témoin (un appel d'outil puis son résultat dans la conversation)."""
    k = cle("SCALEWAY_API_KEY")
    outil = [{"type": "function", "function": {"name": "chercher", "description": "Cherche une formation.",
                                               "parameters": {"type": "object",
                                                              "properties": {"q": {"type": "string"}},
                                                              "required": ["q"]}}}]
    msgs = MESSAGES[:1] + [
        {"role": "user", "content": "Cherche la licence MIASHS à Lille."},
        {"role": "assistant", "content": "", "tool_calls": [{"id": "appel1", "type": "function",
                                                             "function": {"name": "chercher",
                                                                          "arguments": "{\"q\": \"MIASHS Lille\"}"}}]},
        {"role": "tool", "tool_call_id": "appel1", "name": "chercher",
         "content": "[psup:1] Licence MIASHS, Université de Lille, taux d'accès 62 %."},
    ]
    sdk = Mistral(api_key=k, server_url=SERVEUR, timeout_ms=60_000)
    out = {"date": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "appels": []}
    for i in range(2):
        r = sdk.chat.complete(model=MODELE, messages=msgs, temperature=0.3, tools=outil, tool_choice="auto")
        out["appels"].append({"voie": "sdk+outil", "essai": i + 1, "usage": r.usage.model_dump() if r.usage else None,
                              "detail_appel": detail_appel(r)})
    h = httpx.post(f"{SERVEUR}/v1/chat/completions", timeout=60, headers={"Authorization": f"Bearer {k}"},
                   json={"model": MODELE, "temperature": 0.3, "messages": msgs, "tools": outil, "tool_choice": "auto"})
    out["appels"].append({"voie": "http+outil", "essai": 3, "statut": h.status_code, "usage": h.json().get("usage")})
    del k
    Path(sortie).write_text(json.dumps(out, ensure_ascii=False, indent=2))
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    avec_outil(sys.argv[1]) if "--outil" in sys.argv else main(sys.argv[1])
