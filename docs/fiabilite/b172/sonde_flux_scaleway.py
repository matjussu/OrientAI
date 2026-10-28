"""Sonde du 27/10 (B172, ordre 2026-10-27-1515) : la réponse rassemblée par `TransportFlux` depuis le flux de Scaleway
est-elle celle que le SDK lit sans flux ? Et quel silence entre deux morceaux sur un appel qui raisonne ?

Trois appels à glm-5.3 chez Scaleway, payants (estimé sous 0,01 USD) :
- A : demande avec un outil, SDK sans flux (le client de la prod d'avant) ;
- B : la même, SDK avec `TransportFlux` (morceaux bruts relevés) ;
- C : une question qui fait raisonner, avec `TransportFlux` (premier octet, plus long silence).
La clé est lue par son nom dans .env, dans ce processus seulement, jamais affichée.

    .venv/bin/python -m docs.fiabilite.b172.sonde_flux_scaleway SORTIE.json [CHEMIN/.env]
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import httpx
from mistralai.client import Mistral

from src.api.cerveau import SERVEUR_SCALEWAY
from src.api.flux_scaleway import TransportFlux
from src.eval.multiversion.comptage import detail_appel

OUTIL = [{"type": "function", "function": {"name": "lire_fiche", "description": "Lit la fiche d'une formation.",
                                           "parameters": {"type": "object", "properties": {"id": {"type": "string"}},
                                                          "required": ["id"]}}}]
A_OUTIL = [{"role": "system", "content": "Tu dois lire la fiche avec l'outil avant de répondre."},
           {"role": "user", "content": "Que dit la fiche psup:12345 ?"}]
# Réflexion longue voulue (silence entre morceaux mesuré pendant qu'il raisonne) : un problème à étapes.
A_RAISON = [{"role": "user", "content": "Un élève a 14 vœux Parcoursup à répartir entre BTS, BUT et licences, au moins "
                                        "3 de chaque, jamais plus de 6 d'un même type, et deux fois plus de BUT que de "
                                        "licences. Énumère toutes les répartitions possibles en vérifiant chaque "
                                        "contrainte, puis dis laquelle garde le plus d'options."}]


def cle(env: Path) -> str:
    for ligne in env.read_text().splitlines():
        if ligne.startswith("SCALEWAY_API_KEY="):
            return ligne.split("=", 1)[1].strip().strip('"').strip("'")
    raise SystemExit("SCALEWAY_API_KEY absente")


class Releveur(httpx.BaseTransport):
    """Transport réel qui garde une copie des octets du flux (forme des morceaux)."""

    def __init__(self):
        self.interne, self.octets = httpx.HTTPTransport(), []

    def handle_request(self, request):
        r = self.interne.handle_request(request)
        if r.status_code != 200:
            return r
        octets = self.octets

        class Copie(httpx.SyncByteStream):
            def __iter__(self):
                for o in r.stream:
                    octets.append(o)
                    yield o

            def close(self):
                r.close()
        return httpx.Response(r.status_code, headers=r.headers, stream=Copie(), extensions=r.extensions)


def forme(x):
    """Structure d'un objet JSON : clés et types, sans les textes."""
    if isinstance(x, dict):
        return {k: forme(v) for k, v in x.items()}
    if isinstance(x, list):
        return [forme(v) for v in x[:2]]
    return type(x).__name__


def appel(sdk, messages, **kw):
    t0 = time.monotonic()
    r = sdk.chat.complete(model="glm-5.3", messages=messages, temperature=0.3, timeout_ms=120_000, **kw)
    d = r.model_dump()
    return {"secondes": round(time.monotonic() - t0, 2), "forme": forme(d), "detail": detail_appel(r),
            "fin": r.choices[0].finish_reason,
            "texte_caracteres": len(r.choices[0].message.content or "") if isinstance(r.choices[0].message.content, str)
            else None,
            "outils": [(t.function.name, t.function.arguments) for t in (r.choices[0].message.tool_calls or [])]}


def main(sortie: str, env: Path):
    k = cle(env)
    out = {"date": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "serveur": SERVEUR_SCALEWAY}
    sans_flux = Mistral(api_key=k, server_url=SERVEUR_SCALEWAY, timeout_ms=120_000)
    out["A_sans_flux_outil"] = appel(sans_flux, A_OUTIL, tools=OUTIL, tool_choice="auto")
    rel = Releveur()
    flux = TransportFlux(rel)
    avec_flux = Mistral(api_key=k, server_url=SERVEUR_SCALEWAY, timeout_ms=120_000,
                        client=httpx.Client(follow_redirects=True, transport=flux))
    out["B_flux_outil"] = appel(avec_flux, A_OUTIL, tools=OUTIL, tool_choice="auto") | {"mesure": flux.mesure}
    brut = b"".join(rel.octets).decode(errors="replace")
    morceaux = [json.loads(l[5:]) for l in brut.splitlines() if l.startswith("data:") and l[5:].strip() != "[DONE]"]
    out["B_morceaux"] = {"nombre": len(morceaux), "premiers": [forme(m) for m in morceaux[:3]],
                         "avec_outil": [forme(m) for m in morceaux if any((c.get("delta") or {}).get("tool_calls")
                                                                          for c in m.get("choices") or [])][:2],
                         "derniers": [forme(m) for m in morceaux[-2:]], "fin_done": "[DONE]" in brut}
    out["C_flux_raisonnement"] = appel(avec_flux, A_RAISON) | {"mesure": flux.mesure}
    out["egalite_forme_A_B"] = out["A_sans_flux_outil"]["forme"] == out["B_flux_outil"]["forme"]
    Path(sortie).write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(json.dumps({k2: out[k2] for k2 in ("egalite_forme_A_B",)}, ensure_ascii=False))
    for k2 in ("A_sans_flux_outil", "B_flux_outil", "C_flux_raisonnement"):
        a = out[k2]
        print(k2, a["secondes"], a["fin"], a["detail"], a["outils"], a.get("mesure"))


if __name__ == "__main__":
    main(sys.argv[1], Path(sys.argv[2]) if len(sys.argv) > 2 else Path.home() / "projets/OrientIA/.env")
