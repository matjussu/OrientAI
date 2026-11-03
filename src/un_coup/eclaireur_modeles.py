"""Essai d'autres modèles sur le prototype A (ordre 2026-11-02-1825, question de Matteo 14069 et 14073) : les 12 questions
de l'éclaireur A, en série, en alternance, sur le même service v2t. Référence : les bras `prod` et `a1` de l'éclaireur A,
déjà joués, non rejoués. Règle : `docs/un_coup/modeles/REGLE.md`. Aucun lancement sans go de Matteo relayé par Jarvis.

Mesures qui fondent les réglages : `docs/un_coup/modeles/sondes/sonde_modeles.json` et `sonde_modeles_2.json` (02/11) :
- Large 4 accepte low, medium, high et refuse none et max ; en low, le plan de V-INF-01 saute la recherche de procédure ;
- Flash accepte low, high, max et refuse none et medium ; par défaut il réfléchit plus de 4 000 jetons sur une rédaction
  (coupé à 82,7 s), en low 0 jeton, en high 557 jetons (10,3 s) : `high` est le seul réglage qui réfléchit sans durer.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import time
from pathlib import Path
from typing import Any

import httpx

from src.un_coup import eclaireur as ec

LARGE, FLASH, GLM = "mistral-large-4", "zai-glm-5-3-flash", "glm-5.3"
MODELES_ESSAI = (LARGE, FLASH)
# (modèle du plan, réflexion du plan, modèle de la rédaction, réflexion de la rédaction). None : réglage de la prod.
BRAS = {"l4": (LARGE, "high", LARGE, "high"), "f": (FLASH, "high", FLASH, "high"), "m": (GLM, None, FLASH, "high")}
PLAFOND_USD = 2.50
# Premier octet de Flash jusqu'à 11,6 s sur un plan (sonde du 02/11, un seul passage) ; les 15 s de la prod couperaient
# de justesse. Aucun secours sur ces bras : une panne se voit, c'est une mesure.
SILENCE_S = 60.0
# Forme d'id d'appel d'outil exigée par Mistral (`src/un_coup/pipeline.py`, ID_LECTURE). Le bras `m` passe des ids rendus
# par Scaleway à Mistral : ce sens n'a pas été vu au journal de l'éclaireur A (V-INF-20.0 a2 est Mistral puis Scaleway).
ID_MISTRAL = re.compile(r"^[a-zA-Z0-9]{9}$")


def id_mistral(ident: str) -> str:
    return ident if ID_MISTRAL.match(ident or "") else hashlib.sha256((ident or "").encode()).hexdigest()[:9]


def _ids_mistral(messages: list) -> list:
    """Les messages avec des ids d'appels d'outils acceptés par Mistral, sans toucher aux messages reçus."""
    out = []
    for m in messages:
        if not isinstance(m, dict):
            out.append(m)
            continue
        n = dict(m)
        if n.get("tool_call_id"):
            n["tool_call_id"] = id_mistral(n["tool_call_id"])
        if n.get("tool_calls"):
            appels = []
            for tc in n["tool_calls"]:
                if isinstance(tc, dict):
                    appels.append({**tc, "id": id_mistral(tc.get("id"))})
                else:      # objet du SDK, rendu par le plan
                    appels.append({"id": id_mistral(tc.id), "type": "function",
                                   "function": {"name": tc.function.name, "arguments": tc.function.arguments}})
            n["tool_calls"] = appels
        out.append(n)
    return out


class _ChatModeles:
    def __init__(self, client: "ClientModeles"):
        self._c = client

    def complete(self, **kw):
        c = self._c
        if kw.get("model") not in MODELES_ESSAI:
            return c.cerveau.chat.complete(**kw)
        from src.api.cerveau import _motif, entree_appel
        t0 = time.monotonic()
        try:
            r = c.essai.chat.complete(**{**kw, "messages": _ids_mistral(kw["messages"])})
        except Exception as e:  # noqa: BLE001 - inscrit au journal et remonté au pipeline
            c.cerveau.releve.fournisseurs.append(entree_appel("mistral", time.monotonic() - t0, echec=_motif(e),
                                                              **c.mesure_flux()))
            raise
        c.cerveau.releve.fournisseurs.append(entree_appel("mistral", time.monotonic() - t0, r, **c.mesure_flux()))
        return r


class ClientModeles:
    """Le client du service, plus les modèles essayés : servis par Mistral en flux, journalisés comme un appel au cerveau
    (`ClientCerveau` ne journalise pas un modèle qu'il ne connaît pas, et le coupe du premier texte). Tout le reste passe
    au client du service : GLM 5.3 chez Scaleway, filtre, embedding. Un seul relevé."""

    def __init__(self, cerveau, sdk_essai, flux=None):
        from src.eval.multiversion.comptage import ClientCompte
        self.cerveau, self.flux = cerveau, flux
        self.essai = ClientCompte(sdk_essai)
        self.chat = _ChatModeles(self)
        self.embeddings = cerveau.embeddings
        self.nouveau_releve()

    @property
    def releve(self):
        return self.cerveau.releve

    def mesure_flux(self) -> dict:
        m = getattr(self.flux, "mesure", None) or {}
        if self.flux is not None:
            self.flux.mesure = None
        return {k: m[k] for k in ("premier_octet_s", "silence_max_s", "premier_texte_s") if k in m}

    def nouveau_releve(self):
        r = self.cerveau.nouveau_releve()
        self.essai.releve = r
        return r

    def __getattr__(self, nom) -> Any:
        raise AttributeError(f"client.{nom} n'est pas compté : l'ajouter à l'enveloppe avant de jouer")


def cout_garde(t: dict) -> float | None:
    """Coût d'un tour pour la garde : le coût facturé, plus une seconde fois la part de Large 4. Le prix de la doc de
    Mistral (0,7 / 2,1) et celui d'une capture tierce du 22/10 (1,36 / 4,18) se contredisent, d'un facteur 2 à 1,94."""
    c = t.get("cout_facture_usd")
    if c is None:
        return None
    from src.eval.battery.config import PRICES
    u = (t.get("usage") or {}).get(LARGE) or {}
    pin, pout = PRICES[LARGE]
    return c + ((u.get("entree") or 0) * pin + (u.get("sortie") or 0) * pout) / 1e6


def refus_mistral() -> str | None:
    """Un refus de paiement ou de clé chez Mistral arrête le banc au premier tour : le plafond de dépense vaut pour tout
    le workspace, prod comprise (`docs/prod/CONCEPTION-alerte-402.md`, 29/10). Le relevé du tour ne le dirait pas toujours :
    l'embedding se replie sur le lexical et le tour réussit."""
    from src.eval.multiversion.comptage import REFUS
    r = REFUS.en_cours("mistral", 3600)
    return f"refus de Mistral : {r}" if r else None


def bras_modeles(base, client, noms: tuple[str, ...]) -> dict:
    from src.un_coup.pipeline import PipelineUnCoup
    return {n: PipelineUnCoup.depuis(base, modele_plan=BRAS[n][0], effort_plan=BRAS[n][1], modele_redaction=BRAS[n][2],
                                     effort_redaction=BRAS[n][3], client=client) for n in noms}


def construire(noms: tuple[str, ...]):
    import os

    from mistralai.client import Mistral

    from src.api.flux_scaleway import TransportFlux
    from src.v2.pipeline import SERVEUR, TIMEOUT_MS
    service, client, bras = ec.construire()
    flux = TransportFlux(silence_s=SILENCE_S, options_flux={})
    sdk = Mistral(api_key=os.environ["MISTRAL_API_KEY"], server_url=SERVEUR, timeout_ms=TIMEOUT_MS,
                  client=httpx.Client(follow_redirects=True, transport=flux))
    c = ClientModeles(client, sdk, flux)
    return service, c, bras_modeles(bras["prod"], c, noms)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--tag", required=True, help="dossier sous results/un_coup/")
    p.add_argument("--plafond", type=float, default=PLAFOND_USD)
    p.add_argument("--bras", default=",".join(BRAS), help="bras séparés par des virgules")
    p.add_argument("--questions", default="", help="ids séparés par des virgules (défaut : les 12)")
    a = p.parse_args(argv)
    noms = tuple(a.bras.split(","))
    ec._cles()
    service, client, bras = construire(noms)
    qs = ec.questions()
    if a.questions:
        qs = [q for q in qs if q["id"] in a.questions.split(",")]
    from src.eval.battery.runner import code_state
    from src.un_coup import pipeline as uc
    entete = {"tag": a.tag, "code": code_state(), "empreinte": service.empreinte, "cerveau": service.cerveau,
              "date_figee": ec.DATE_FIGEE, "bras": {n: BRAS[n] for n in noms}, "note_plan": uc.NOTE_PLAN,
              "note_redaction": uc.consigne(uc.NOTE_REDACTION), "note_fin": uc.consigne(uc.NOTE_FIN)}
    print(f"src_v2_sha {service.empreinte['src_v2_sha']}, base {service.empreinte['base_sha_fichier']} ; {len(qs)} questions "
          f"x {len(noms)} bras {noms}, plafond {a.plafond} USD (garde : Large 4 compté deux fois)")
    bilan = ec.jouer(client, bras, qs, ec.RACINE / "results/un_coup" / a.tag, a.plafond, entete=entete, noms=noms,
                     cout_garde=cout_garde, arret_externe=refus_mistral)
    return 0 if not bilan["arret"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
