"""Sonde appariée du 27/10 au soir (B172, après la mise en prod) : le flux ralentit-il les appels à Scaleway ?

Témoins de prod du 27/10 : 38 à 53 jetons de sortie par seconde d'appel, contre 142 à 229 le 26/10 sans flux. Trois
paires de la même demande, avec et sans flux, dans un ordre alterné (sans flux d'abord, puis avec flux d'abord, ...),
`max_tokens` 600. Débit = jetons de sortie / durée de l'appel. Payant : 6 appels, estimé sous 0,03 USD.

    .venv/bin/python -m docs.fiabilite.b172.sonde_appariee SORTIE.json [CHEMIN/.env]
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import httpx
from mistralai.client import Mistral

from docs.fiabilite.b172.sonde_flux_scaleway import cle
from src.api.cerveau import SERVEUR_SCALEWAY
from src.api.flux_scaleway import TransportFlux

DEMANDE = [{"role": "user", "content": "Explique en détail, en une vingtaine de phrases, comment un lycéen peut comparer "
                                       "un BTS, un BUT et une licence pour choisir son orientation."}]


def un_appel(sdk, flux: TransportFlux | None) -> dict:
    t0 = time.monotonic()
    r = sdk.chat.complete(model="glm-5.3", messages=DEMANDE, temperature=0.3, max_tokens=600, timeout_ms=120_000)
    s = time.monotonic() - t0
    sortie = r.usage.completion_tokens
    return {"flux": flux is not None, "secondes": round(s, 2), "sortie": sortie, "debit": round(sortie / s, 1),
            "fin": r.choices[0].finish_reason, **({"premier_octet_s": flux.mesure["premier_octet_s"]} if flux else {})}


def main(sortie: str, env: Path):
    k = cle(env)
    sans = Mistral(api_key=k, server_url=SERVEUR_SCALEWAY, timeout_ms=120_000)
    flux = TransportFlux()
    avec = Mistral(api_key=k, server_url=SERVEUR_SCALEWAY, timeout_ms=120_000,
                   client=httpx.Client(follow_redirects=True, transport=flux))
    paires = []
    for i in range(3):
        ordre = [(sans, None), (avec, flux)] if i % 2 == 0 else [(avec, flux), (sans, None)]
        paires.append([un_appel(sdk, f) for sdk, f in ordre])
        print(i, paires[-1])
    out = {"date": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "paires": paires}
    Path(sortie).write_text(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], Path(sys.argv[2]) if len(sys.argv) > 2 else Path.home() / "projets/OrientIA/.env")
