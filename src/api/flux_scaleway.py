"""Appel du cerveau chez Scaleway en flux, pour distinguer un fournisseur muet d'un modèle qui écrit (B172, ordre
2026-10-27-1515).

Pourquoi : d'environ 11h00 à 11h34 le 27/10, Scaleway ne répondait plus et chaque appel au cerveau a attendu l'échéance
(121 à 123 s, `ReadTimeout`) pour un secours vide, sans bascule vers Mistral : la règle P1 interdit de rejouer un
dépassement de temps (`results/multiversion/2026-10-27_banc_v2q/AVENANT-reprise.md`, section 1 ; mesure dans
`docs/fiabilite/b172/MESURE.md`). Sans flux, le client ne voit aucun octet avant la réponse complète : une panne et un
long raisonnement se ressemblent jusqu'à l'échéance. En flux, un modèle qui raisonne envoie des octets en continu ; un
fournisseur en panne n'en envoie aucun.

Ce transport se place sous le client SDK de Scaleway (`httpx.Client(transport=...)`). Le SDK envoie sa requête
ordinaire, sans flux ; le transport la rejoue en flux (`stream`, `stream_options.include_usage`), puis rend au SDK la
réponse JSON complète, rassemblée depuis le flux. Le SDK, `src/api/cerveau.py` et le pipeline (`src/v2`) lisent donc
le même objet qu'avant.

- **Silence** : aucun octet pendant `SILENCE_S` (en-têtes, premier octet ou entre deux morceaux) lève
  `FournisseurMuet`, une erreur réseau qui n'est PAS un dépassement de temps : `cerveau.doit_basculer` la rejoue chez
  Mistral, avec ce qui reste du délai.
- **Échéance** : le délai que le pipeline a donné (`timeout_ms`) reste le plafond total ; un flux qui écrit encore à son
  terme lève `httpx.ReadTimeout`, comme avant (P1 : pas de bascule, même demande, même emballement).
- Une erreur HTTP (statut, ou erreur dans le flux) remonte au SDK avec son statut, comme une réponse sans flux.

Levier de falsification (règle 9), `ORIENTIA_SABOTAGE_CERVEAU=silence_ignoree` : le silence n'est plus surveillé, le
transport attend l'échéance comme l'appel d'avant (le défaut du 27/10 revient).

Texte du raisonnement, au banc seulement (ordre 2026-10-28-0840, point 1, décision de Jarvis du 29/10) : avec
`ORIENTIA_BANC_RAISONNEMENT=1`, `mesure` garde aussi `raisonnement_texte`, le raisonnement reçu dans le flux, y compris
celui d'un appel coupé par l'échéance (les morceaux lus avant le `ReadTimeout`). Sans lui, la trace n'a que des comptes
de jetons : le SDK Mistral jette `reasoning_content` de la réponse rassemblée (vérifié hors ligne le 29/10,
`docs/chiffres/PROPOSITION-voie-designation.md`, section 1). Le drapeau n'est jamais posé en prod : `/health` le montre
(`cerveau.banc_raisonnement`) et le canary rougit. Absent, le transport est celui de `main` à l'octet
(`tests/api/test_flux_raisonnement.py`, témoin figé). Leviers : `raisonnement_hors_banc` (le texte est gardé sans le
drapeau), `raisonnement_partiel_perdu` (le texte d'un appel coupé est jeté).
"""
from __future__ import annotations

import json
import os
import time
from typing import Callable

import httpx

# Mesure : `docs/fiabilite/b172/MESURE.md`, section 2. Premier octet chez Scaleway, en flux : 1,98 s au plus sur les 37
# appels du rejeu du 20/10, 4,28 s sur un appel de la sonde du 27/10 ; chez Mistral, même modèle, 12,0 s au plus au
# rejeu du 20/10. Plus long silence entre deux morceaux, sonde du 27/10 : 0,68 s sur une réflexion de 95 s (11 191
# jetons de raisonnement). 15 s : au-dessus de tout premier octet mesuré sur ce modèle, plus de vingt fois le plus long
# silence en cours de réflexion.
SILENCE_S = 15.0
DRAPEAU_RAISONNEMENT = "ORIENTIA_BANC_RAISONNEMENT"


class FournisseurMuet(httpx.TransportError):
    """Aucun octet du fournisseur pendant `SILENCE_S` : panne, pas emballement (B172)."""


def _sabotage() -> str | None:
    from src.api.cerveau import _sabotage as s
    return s()


def capture_raisonnement() -> bool:
    """Le drapeau de banc qui garde le texte du raisonnement dans `mesure` (jamais posé en prod)."""
    return os.environ.get(DRAPEAU_RAISONNEMENT) == "1" or _sabotage() == "raisonnement_hors_banc"


def _raisonnement(morceaux: list[dict]) -> str:
    """Le texte du raisonnement des morceaux reçus, lu comme `_rassembler` le lit. Une ligne pas encore finie quand le
    flux est coupé n'y est pas (elle reste dans le tampon)."""
    texte = []
    for m in morceaux:
        for ch in m.get("choices") or []:
            d = ch.get("delta") or {}
            r = d.get("reasoning_content") or d.get("reasoning")
            if isinstance(r, str):
                texte.append(r)
    return "".join(texte)


def _rassembler(morceaux: list[dict]) -> dict:
    """Réponse sans flux (`chat.completion`) à partir des morceaux du flux : texte, raisonnement, appels d'outils
    (arguments recollés par index), raison de fin et usage du dernier morceau."""
    tete = next((m for m in morceaux if m.get("choices") is not None), morceaux[0] if morceaux else {})
    texte, raisonnement, outils, fin, usage = [], [], {}, None, None
    for m in morceaux:
        if m.get("usage"):
            usage = m["usage"]
        for ch in m.get("choices") or []:
            fin = ch.get("finish_reason") or fin
            d = ch.get("delta") or {}
            if isinstance(d.get("content"), str):
                texte.append(d["content"])
            r = d.get("reasoning_content") or d.get("reasoning")
            if isinstance(r, str):
                raisonnement.append(r)
            for i, tc in enumerate(d.get("tool_calls") or []):
                a = outils.setdefault(tc.get("index", i), {"id": None, "type": "function",
                                                            "function": {"name": None, "arguments": ""}})
                a["id"] = tc.get("id") or a["id"]
                f = tc.get("function") or {}
                a["function"]["name"] = f.get("name") or a["function"]["name"]
                if isinstance(f.get("arguments"), str):
                    a["function"]["arguments"] += f["arguments"]
    # Sans texte, `None` comme la réponse sans flux (sonde du 27/10, appel A avec outil : `content` None).
    message = {"role": "assistant", "content": "".join(texte) or None,
               "tool_calls": [outils[k] for k in sorted(outils)] or None}
    if raisonnement:
        message["reasoning_content"] = "".join(raisonnement)
    return {"id": tete.get("id"), "object": "chat.completion", "created": tete.get("created"), "model": tete.get("model"),
            "choices": [{"index": 0, "message": message, "finish_reason": fin}], "usage": usage}


class TransportFlux(httpx.BaseTransport):
    """Transport du client Scaleway. `mesure` : premier octet, plus long silence et durée du dernier appel au cerveau
    (un client par fil, donc un transport par fil : `cerveau.ClientCerveau` la recopie dans le journal du tour)."""

    def __init__(self, interne: httpx.BaseTransport | None = None, silence_s: float = SILENCE_S,
                 horloge: Callable[[], float] = time.monotonic):
        self._interne = interne or httpx.HTTPTransport()
        self.silence_s = silence_s
        self.horloge = horloge
        self.mesure: dict | None = None

    def handle_request(self, request: httpx.Request) -> httpx.Response:
        if request.method != "POST" or not request.url.path.endswith("/chat/completions"):
            return self._interne.handle_request(request)
        corps = json.loads(request.read() or b"{}")
        if corps.get("stream"):
            return self._interne.handle_request(request)
        corps["stream"], corps["stream_options"] = True, {"include_usage": True}
        delais = request.extensions.get("timeout") or {}
        total = delais.get("read") or 120.0
        silence = total if _sabotage() == "silence_ignoree" else min(self.silence_s, total)
        entetes = [(k, v) for k, v in request.headers.multi_items() if k.lower() not in ("content-length", "accept",
                                                                                          "accept-encoding")]
        flux = httpx.Request("POST", request.url, headers=entetes + [("accept", "text/event-stream"),
                                                                     ("accept-encoding", "identity")],
                             content=json.dumps(corps).encode(),
                             extensions={**request.extensions,
                                         "timeout": {**delais, "connect": min(delais.get("connect") or silence, silence),
                                                     "read": silence}})
        t0 = self.horloge()
        self.mesure = mesure = {"premier_octet_s": None, "silence_max_s": None}
        if capture_raisonnement():
            mesure["raisonnement_texte"] = ""          # au banc, un appel sans aucun octet le dit aussi

        def muet(e: Exception) -> Exception:
            ecoule = self.horloge() - t0
            if _sabotage() == "silence_ignoree":
                return e
            if isinstance(e, httpx.TimeoutException) and ecoule < total - 0.05:
                return FournisseurMuet(f"aucun octet de Scaleway pendant {silence:g} s ({ecoule:.1f} s écoulées)")
            return e

        try:
            reponse = self._interne.handle_request(flux)
        except httpx.TimeoutException as e:
            raise muet(e) from e
        if reponse.status_code != 200:
            contenu = reponse.read()
            reponse.close()
            return httpx.Response(reponse.status_code, headers=[(k, v) for k, v in reponse.headers.multi_items()
                                                                if k.lower() not in ("content-length", "transfer-encoding")],
                                  content=contenu, request=request)
        morceaux, tampon, dernier, fini = [], b"", t0, False
        try:
            for octets in reponse.stream:
                maintenant = self.horloge()
                if mesure["premier_octet_s"] is None:
                    mesure["premier_octet_s"] = round(maintenant - t0, 3)
                mesure["silence_max_s"] = round(max(mesure["silence_max_s"] or 0.0, maintenant - dernier), 3)
                dernier = maintenant
                if maintenant - t0 > total:
                    raise httpx.ReadTimeout(f"échéance de {total:g} s dépassée, le flux écrit encore")
                tampon += octets
                *lignes, tampon = tampon.split(b"\n")
                for ligne in lignes:
                    ligne = ligne.strip()
                    if not ligne.startswith(b"data:"):
                        continue
                    donnee = ligne[5:].strip()
                    if donnee == b"[DONE]":
                        fini = True
                        break
                    m = json.loads(donnee)
                    if m.get("error"):
                        statut = m["error"].get("code") if isinstance(m["error"], dict) else None
                        return httpx.Response(statut if isinstance(statut, int) and statut >= 400 else 502,
                                              json=m, request=request)
                    morceaux.append(m)
                if fini:
                    break
        except httpx.TimeoutException as e:
            raise muet(e) from e
        finally:
            reponse.close()
            mesure["secondes"] = round(self.horloge() - t0, 3)
            if capture_raisonnement() and (fini or _sabotage() != "raisonnement_partiel_perdu"):
                mesure["raisonnement_texte"] = _raisonnement(morceaux)
        if not fini and not any(ch.get("finish_reason") for m in morceaux for ch in m.get("choices") or []):
            raise httpx.RemoteProtocolError("flux de Scaleway interrompu avant sa fin")
        return httpx.Response(200, headers={"content-type": "application/json"},
                              content=json.dumps(_rassembler(morceaux)).encode(), request=request)
