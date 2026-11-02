"""Fournisseur du cerveau : Mistral ou Scaleway, Mistral en secours appel par appel (ordre 2026-10-20-1015, go de Matteo
13095, périmètre 13096).

Pourquoi : banc du 20/10 (`_orientai-ref/diagnostic-latence-2026-10-20/RAPPORT-mistral-scaleway.md`), le même GLM 5.3
servi par Scaleway a répondu en 27,2 s de médiane contre 48,7 s chez Mistral, 0 échec sur 12 contre 2. Seul le cerveau
change de fournisseur : le filtre (mistral-small) et l'embedding (mistral-embed) n'existent que chez Mistral et y restent.

Choix par `ORIENTIA_CERVEAU` (`mistral` par défaut, ou `scaleway`), lu une fois au démarrage. En `mistral`, le service
construit exactement le client d'avant (`ClientCompte` autour du SDK Mistral) : fusionner ce code ne change rien.

Bascule (section 5 du rapport) : un appel au cerveau ne garde aucun état chez le fournisseur, on renvoie toute la
conversation à chaque fois ; un appel refusé par Scaleway est donc rejoué tel quel chez Mistral, dans le même appel du
pipeline. On bascule sur une erreur HTTP de `STATUTS_BASCULE` ou une erreur réseau. Jamais sur un dépassement de temps
(règle P1 du lot C, `src/v2/pipeline.py` : même demande, même emballement) ni sur un 400 ou un 422 (la demande est la
nôtre : l'autre fournisseur la refuserait aussi, et la bascule cacherait le défaut).

B172 (ordre 2026-10-27-1515, amendement de P1, `docs/fiabilite/b172/CONTRAT-P1-amendement.md`) : l'appel à Scaleway
passe en flux (`src/api/flux_scaleway.py`), et un fournisseur qui ne rend AUCUN octet pendant `SILENCE_S` lève
`FournisseurMuet`, qui bascule : ce n'est pas un emballement, rien n'est écrit. Un flux qui écrit jusqu'à l'échéance
reste un dépassement de temps, sans bascule. Panne du 27/10, 11h00-11h34 : chaque tour attendait 120 s pour un secours
vide.

Le pipeline contrôle que le modèle rendu est celui demandé (`glm-5.3` en mode Scaleway). Quand Mistral sert le secours,
ce client fait le même contrôle avec le nom de Mistral (`zai-glm-5-3`), puis présente la réponse sous le nom demandé ;
le fournisseur réel de chaque appel est relevé à part (`Releve.fournisseurs`, journal du tour) et le comptage des jetons
se fait sous le nom réel de chaque fournisseur (`cout_usd` au bon tarif).

Leviers de falsification (règle 9), `ORIENTIA_SABOTAGE_CERVEAU`, jamais posés en prod (`/health` les montre et le
canary rougit) :
- `scaleway_en_panne` : chaque appel à Scaleway rend un 503 simulé, avant tout réseau (exerce la vraie bascule) ;
- `bascule_absente` : l'erreur de Scaleway remonte telle quelle au lieu de basculer ;
- `depassement_rejoue` : un dépassement de temps chez Scaleway bascule aussi (viole P1) ;
- `modele_secours_non_controle` : le nom du modèle rendu par Mistral en secours n'est plus contrôlé ;
- `appel_sans_cache` : l'entrée d'un appel abouti perd son cache (journal par appel, ordre 2026-10-26-1100) ;
- `appel_non_journalise` : un appel abouti chez Scaleway n'écrit pas son entrée ;
- `silence_ignoree` : le silence de Scaleway n'est plus surveillé, l'appel attend l'échéance sans basculer (B172) ;
- `secours_rejoue_effort` : le secours chez Mistral garde `reasoning_effort: "none"`, que Mistral refuse (B153).

Journal par appel (ordre 2026-10-26-1100, go de Matteo 13470) : chaque entrée de `Releve.fournisseurs` porte aussi les
jetons de la réponse (`comptage.detail_appel` : entree, cache, sortie, raisonnement, fin, et cache_cree chez Scaleway).
Le journal du tour la reprend dans son champ `appels` (`src/api/v2.py`, `_journal`).
"""
from __future__ import annotations

import os
import time
from typing import Any, Callable

import httpx

SERVEUR_SCALEWAY = "https://api.scaleway.ai"
# Nom du même GLM 5.3 chez Scaleway, rendu tel quel dans `r.model` (sonde du 20/10, `sondes/sonde_sdk_scaleway.py`).
MODELE_SCALEWAY = "glm-5.3"
FOURNISSEURS = ("mistral", "scaleway")
# 423 : « modèle bloqué », rendu par Scaleway le 20/10 au matin avant le déblocage du compte. 401 et 403 : une clé
# refusée chez Scaleway ne doit pas priver l'élève de réponse quand Mistral peut la donner (ajout à la liste de l'ordre,
# signalé à Jarvis au point d'étape).
STATUTS_BASCULE = frozenset({401, 403, 423, 429})
SABOTAGES = ("scaleway_en_panne", "bascule_absente", "depassement_rejoue", "modele_secours_non_controle",
             "appel_sans_cache", "appel_non_journalise", "silence_ignoree", "secours_rejoue_effort")
# B153 (ordre 2026-10-27-0735, repris de feat/vitesse-lot2 ef4408ae pour l'ordre 2026-11-02-1500) : valeurs de
# `reasoning_effort` que Mistral refuse sur zai-glm-5-3, retirées du secours. Mesure : sonde du 26/10
# (`docs/vitesse/lot1/sondes/repli_mistral.json` de feat/vitesse-lot2, BACKLOG B148) : « none » rendu en 400, `low` accepté.
# Sans le réglage, Mistral raisonne par défaut : le secours sert, il ne coupe pas la réflexion.
EFFORTS_REFUSES_MISTRAL = frozenset({"none"})


def _sabotage() -> str | None:
    s = os.environ.get("ORIENTIA_SABOTAGE_CERVEAU") or None
    return s if s in SABOTAGES else None


def choix() -> dict:
    """Le fournisseur demandé par `ORIENTIA_CERVEAU` et celui qui sert vraiment. Une valeur inconnue ou une clé Scaleway
    absente ne coupe pas le service : Mistral sert, et `anomalie` le dit (`/health`, le canary rougit)."""
    demande = (os.environ.get("ORIENTIA_CERVEAU") or "mistral").strip()
    anomalie = None
    if demande not in FOURNISSEURS:
        anomalie = f"ORIENTIA_CERVEAU={demande!r} inconnue ; connues : {', '.join(FOURNISSEURS)}"
    elif demande == "scaleway" and not os.environ.get("SCALEWAY_API_KEY"):
        anomalie = "SCALEWAY_API_KEY absente"
    return {"demande": demande, "actif": demande if anomalie is None else "mistral", "anomalie": anomalie}


def sante(c: dict) -> dict:
    """Bloc `cerveau` de `/health` : le fournisseur actif, son modèle et son serveur, le secours."""
    from src.v2.pipeline import MODELE, SERVEUR
    if c["actif"] == "scaleway":
        from src.api.flux_scaleway import SILENCE_S
        actif = {"actif": "scaleway", "modele": MODELE_SCALEWAY, "serveur": SERVEUR_SCALEWAY,
                 "secours": {"fournisseur": "mistral", "modele": MODELE, "serveur": SERVEUR}, "silence_s": SILENCE_S}
    else:
        actif = {"actif": "mistral", "modele": MODELE, "serveur": SERVEUR, "secours": None}
    return {**actif, "demande": c["demande"], "anomalie": c["anomalie"], "sabotage": _sabotage()}


def doit_basculer(e: Exception) -> bool:
    """Erreur de Scaleway qui justifie de rejouer l'appel chez Mistral."""
    from src.api.flux_scaleway import FournisseurMuet
    if isinstance(e, FournisseurMuet):
        return True                                     # B172 : aucun octet, rien d'écrit, pas un emballement
    if isinstance(e, httpx.TimeoutException):
        return _sabotage() == "depassement_rejoue"
    if isinstance(e, httpx.TransportError):
        return True
    from mistralai.client import errors
    if isinstance(e, errors.NoResponseError):
        return True
    statut = getattr(e, "status_code", None)
    return isinstance(statut, int) and (statut >= 500 or statut in STATUTS_BASCULE)


def panne_simulee() -> Exception:
    from mistralai.client import errors
    requete = httpx.Request("POST", f"{SERVEUR_SCALEWAY}/v1/chat/completions")
    return errors.SDKError("API error occurred", httpx.Response(503, request=requete, text="panne simulée"),
                           "panne simulée (ORIENTIA_SABOTAGE_CERVEAU=scaleway_en_panne)")


def _motif(e: Exception) -> str:
    statut = getattr(e, "status_code", None)
    return (f"HTTP {statut}" if isinstance(statut, int) else type(e).__name__)[:80]


def entree_appel(fournisseur: str, secondes: float, r=None, **reste) -> dict:
    """Une entrée de `Releve.fournisseurs` : le fournisseur et la durée de l'appel, les jetons de la réponse quand il y
    en a une, puis `echec`, `secours`, `motif`."""
    from src.eval.multiversion.comptage import detail_appel
    e = {"fournisseur": fournisseur, "secondes": round(secondes, 2)}
    if r is not None:
        e.update(detail_appel(r))
        if _sabotage() == "appel_sans_cache":
            e["cache"] = None
    return {**e, **reste}


class _ChatCerveau:
    def __init__(self, client: "ClientCerveau"):
        self._c = client

    def complete(self, **kw):
        c = self._c
        if kw.get("model") != MODELE_SCALEWAY:
            return c.mistral.chat.complete(**kw)       # le filtre (et tout autre modèle) reste chez Mistral
        from src.v2.pipeline import MODELE, PanneModele
        t0 = c.horloge()
        try:
            if _sabotage() == "scaleway_en_panne":
                raise panne_simulee()
            r = c.scaleway.chat.complete(**kw)
            if _sabotage() != "appel_non_journalise":
                c.releve.fournisseurs.append(entree_appel("scaleway", c.horloge() - t0, r, **c.mesure_flux()))
            return r
        except Exception as e:  # noqa: BLE001 - trié par doit_basculer, sinon remonté tel quel au pipeline
            ecoule = c.horloge() - t0
            c.releve.fournisseurs.append(entree_appel("scaleway", ecoule, echec=_motif(e), **c.mesure_flux()))
            if _sabotage() == "bascule_absente" or not doit_basculer(e):
                raise
            erreur = e
        # Secours chez Mistral : même demande, nom de Mistral, et ce qui reste du délai que le pipeline a donné.
        kw2 = {**kw, "model": MODELE}
        retire = kw2.get("reasoning_effort") if kw2.get("reasoning_effort") in EFFORTS_REFUSES_MISTRAL else None
        if retire and _sabotage() != "secours_rejoue_effort":
            del kw2["reasoning_effort"]
        else:
            retire = None
        if "timeout_ms" in kw:
            reste = int(kw["timeout_ms"] - ecoule * 1000)
            if reste <= 0:
                raise erreur
            kw2["timeout_ms"] = reste
        t1 = c.horloge()
        try:
            r = c.mistral.chat.complete(**kw2)
        except Exception as e2:  # noqa: BLE001 - les deux ont échoué : le pipeline décide (nouvel essai, échéance)
            c.releve.fournisseurs.append(entree_appel("mistral", c.horloge() - t1, echec=_motif(e2), secours=True))
            raise e2 from erreur
        c.releve.fournisseurs.append(entree_appel("mistral", c.horloge() - t1, r, secours=True, motif=_motif(erreur),
                                                  **({"effort_retire": retire} if retire else {})))
        if r.model and r.model != MODELE and _sabotage() != "modele_secours_non_controle":
            raise PanneModele(f"secours : modèle rendu {r.model!r} différent du modèle demandé {MODELE!r}")
        r.model = MODELE_SCALEWAY      # contrôlé ci-dessus ; le fournisseur réel est dans le relevé
        return r

    async def stream_async(self, **kw):
        return await self._c.mistral.chat.stream_async(**kw)


class ClientCerveau:
    """Client du fil quand le cerveau est servi par Scaleway : même interface que `ClientCompte` (chat, embeddings,
    `nouveau_releve`). Deux `ClientCompte` partagent un seul relevé, chacun compte sous le nom de son fournisseur."""

    def __init__(self, sdk_mistral, sdk_scaleway, horloge: Callable[[], float] = time.monotonic, flux=None):
        from src.eval.multiversion.comptage import ClientCompte
        self.mistral = ClientCompte(sdk_mistral)
        self.scaleway = ClientCompte(sdk_scaleway, fournisseur="scaleway")   # ses refus ne disent rien de la clé Mistral
        self.horloge = horloge
        self.flux = flux          # `flux_scaleway.TransportFlux` sous le SDK de Scaleway (B172), ou None
        if flux is not None:
            flux.mesure = None
        self.chat = _ChatCerveau(self)
        self.embeddings = self.mistral.embeddings
        self.nouveau_releve()

    def mesure_flux(self) -> dict:
        """Premier octet et plus long silence du dernier appel à Scaleway (B172), puis remis à zéro : un appel qui
        n'est pas passé par le transport n'hérite pas de la mesure du précédent."""
        m = getattr(self.flux, "mesure", None) or {}
        if self.flux is not None:
            self.flux.mesure = None
        return {k: m[k] for k in ("premier_octet_s", "silence_max_s", "premier_texte_s") if k in m}

    def nouveau_releve(self):
        from src.eval.multiversion.comptage import Releve
        r = Releve()
        r.fournisseurs = []       # un élément par appel au cerveau, journalisé par le tour (src/api/v2.py, _journal)
        self.releve = self.mistral.releve = self.scaleway.releve = r
        return r

    def __getattr__(self, nom) -> Any:
        raise AttributeError(f"client.{nom} n'est pas compté : l'ajouter à l'enveloppe avant de jouer la prod")
