"""Sonde du 26/10 (ordre 2026-10-26-1100) : quels champs d'usage rend chaque fournisseur du cerveau, et sous quel nom le
raisonnement. Un appel par fournisseur, petite question, même SDK que la prod (Mistral SDK, server_url Scaleway).

Les clés sont lues par nom dans .env, dans ce processus seulement (jamais dans le shell), et jamais affichées.
Sortie : usage brut (SDK model_dump) + JSON HTTP brut de l'usage, finish_reason, modèle rendu.
"""
import json
import sys
import time
from pathlib import Path

import httpx
from mistralai.client import Mistral

ENV = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parents[4] / ".env"


def cle(nom):
    for ligne in ENV.read_text().splitlines():
        if ligne.startswith(nom + "="):
            return ligne.split("=", 1)[1].strip().strip('"').strip("'")
    raise SystemExit(f"{nom} absente")


MESSAGES = [{"role": "user", "content": "Combien font 17 fois 23 ? Réponds par le nombre seul."}]
OUTIL = [{"type": "function", "function": {"name": "chercher", "description": "Cherche une formation.",
                                           "parameters": {"type": "object", "properties": {"q": {"type": "string"}},
                                                          "required": ["q"]}}}]
CIBLES = {
    "scaleway": ("https://api.scaleway.ai", "SCALEWAY_API_KEY", "glm-5.3"),
    "mistral": ("https://api.eu.mistral.ai", "MISTRAL_API_KEY", "zai-glm-5-3"),
}


def main(sortie):
    out = {"date": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "appels": []}
    for nom, (serveur, var, modele) in CIBLES.items():
        k = cle(var)
        sdk = Mistral(api_key=k, server_url=serveur, timeout_ms=60_000)
        t0 = time.monotonic()
        r = sdk.chat.complete(model=modele, messages=MESSAGES, temperature=0.3)
        out["appels"].append({"fournisseur": nom, "voie": "sdk", "modele_rendu": r.model,
                              "secondes": round(time.monotonic() - t0, 2),
                              "finish_reason": r.choices[0].finish_reason,
                              "usage": r.usage.model_dump() if r.usage else None,
                              "texte": (r.choices[0].message.content or "")[:40] if isinstance(
                                  r.choices[0].message.content, str) else type(r.choices[0].message.content).__name__})
        # même demande en HTTP brut, avec un outil : le JSON d'usage tel que l'API l'écrit, et finish_reason d'outil
        t0 = time.monotonic()
        h = httpx.post(f"{serveur}/v1/chat/completions", timeout=60,
                       headers={"Authorization": f"Bearer {k}"},
                       json={"model": modele, "temperature": 0.3, "tools": OUTIL, "tool_choice": "auto",
                             "messages": [{"role": "user", "content": "Cherche une licence de maths à Lyon."}]})
        j = h.json()
        out["appels"].append({"fournisseur": nom, "voie": "http", "statut": h.status_code,
                              "secondes": round(time.monotonic() - t0, 2), "modele_rendu": j.get("model"),
                              "finish_reason": (j.get("choices") or [{}])[0].get("finish_reason"),
                              "usage": j.get("usage")})
        del k
    Path(sortie).write_text(json.dumps(out, ensure_ascii=False, indent=2))
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main(sys.argv[1])
