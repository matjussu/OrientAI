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


class FournisseurMuet(httpx.TransportError):
    """Aucun octet du fournisseur pendant `SILENCE_S` : panne, pas emballement (B172)."""


def _sabotage() -> str | None:
    from src.api.cerveau import _sabotage as s
    return s()


def _parts(contenu) -> tuple[str, str]:
    """(texte, réflexion) d'un `delta.content`. Scaleway rend une chaîne ; Mistral rend une chaîne ou une liste de blocs
    `text` et `thinking` (sonde du 02/11 sur mistral-large-4 et zai-glm-5-3-flash, `docs/un_coup/modeles/sondes/`)."""
    if isinstance(contenu, str):
        return contenu, ""
    texte, pensee = [], []
    for p in contenu if isinstance(contenu, list) else []:
        if not isinstance(p, dict):
            continue
        if p.get("type") == "text" and isinstance(p.get("text"), str):
            texte.append(p["text"])
        elif p.get("type") == "thinking":
            pensee += [q["text"] for q in p.get("thinking") or [] if isinstance(q, dict) and isinstance(q.get("text"), str)]
    return "".join(texte), "".join(pensee)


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
            t, pense = _parts(d.get("content"))
            if t:
                texte.append(t)
            if pense:
                raisonnement.append(pense)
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
    (un client par fil, donc un transport par fil : `cerveau.ClientCerveau` la recopie dans le journal du tour).

    `premier_texte_s` (ordre 2026-11-02-1500, prototype A) : arrivée du premier morceau de texte (`delta.content` non
    vide), c'est-à-dire le premier mot que l'élève pourrait lire si le texte était diffusé ; None sans texte (appel
    d'outils). La réflexion arrive dans un autre champ et ne compte pas."""

    def __init__(self, interne: httpx.BaseTransport | None = None, silence_s: float = SILENCE_S,
                 horloge: Callable[[], float] = time.monotonic, options_flux: dict | None = None):
        self._interne = interne or httpx.HTTPTransport()
        self.silence_s = silence_s
        # Scaleway a besoin de `include_usage` pour rendre l'usage ; Mistral le rend sans (sonde du 02/11), et le
        # paramètre n'y a pas été essayé : `options_flux={}` pour ne pas l'envoyer.
        self.options_flux = {"include_usage": True} if options_flux is None else options_flux
        self.horloge = horloge
        self.mesure: dict | None = None

    def handle_request(self, request: httpx.Request) -> httpx.Response:
        if request.method != "POST" or not request.url.path.endswith("/chat/completions"):
            return self._interne.handle_request(request)
        corps = json.loads(request.read() or b"{}")
        if corps.get("stream"):
            return self._interne.handle_request(request)
        corps["stream"] = True
        if self.options_flux:
            corps["stream_options"] = self.options_flux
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
        self.mesure = mesure = {"premier_octet_s": None, "silence_max_s": None, "premier_texte_s": None}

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
                    if mesure["premier_texte_s"] is None and any(
                            _parts((ch.get("delta") or {}).get("content"))[0] for ch in m.get("choices") or []):
                        mesure["premier_texte_s"] = round(maintenant - t0, 3)
                if fini:
                    break
        except httpx.TimeoutException as e:
            raise muet(e) from e
        finally:
            reponse.close()
            mesure["secondes"] = round(self.horloge() - t0, 3)
        if not fini and not any(ch.get("finish_reason") for m in morceaux for ch in m.get("choices") or []):
            raise httpx.RemoteProtocolError("flux de Scaleway interrompu avant sa fin")
        return httpx.Response(200, headers={"content-type": "application/json"},
                              content=json.dumps(_rassembler(morceaux)).encode(), request=request)
