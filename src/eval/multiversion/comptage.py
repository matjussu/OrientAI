"""Compteur de tokens autour du client Mistral de la prod (protocole results/multiversion/PROTOCOLE.md, section 2).

Tous les appels du chemin servi passent par le client unique donné à `make_production_pipeline` (mesuré le 25/09 :
`chat.complete`, `chat.stream_async`, `embeddings.create`, grep sur src/ hors eval et experimental). L'enveloppe les
laisse passer tels quels et relève l'usage rendu par l'API.

En stream, le générateur quitte la boucle à la balise de fin (`src/rag/generator.py`, `_CLOSE_TAG`), avant le bloc
qui porte l'usage. À la fermeture, l'enveloppe lit le reste du flux pour récupérer cet usage et chronomètre cette
lecture (`drain_s`). Un appel dont l'usage n'a pas été lu est compté « non mesuré », jamais zéro.
"""
from __future__ import annotations

import logging
import os
import threading
import time
from dataclasses import dataclass, field

_log = logging.getLogger(__name__)

# Alerte sur les refus de paiement ou de clé (docs/prod/CONCEPTION-alerte-402.md) : 401, 402, 403 disent que la clé ne
# sert plus ; 429 et 5xx sont des pannes passagères, pas un refus de la clé.
STATUTS_REFUS = (401, 402, 403)


class RegistreRefus:
    """Refus et succès des appels réels, par fournisseur, pour tout le processus (lu par `src/api/controle_cle.py`).

    Refus en cours : le dernier refus est plus récent que le dernier succès et date de moins de `fenetre_s`. Un succès
    l'éteint : le premier tour réussi après la levée d'un plafond remet le bloc au vert sans geste."""

    def __init__(self, horloge=time.monotonic):
        self._horloge = horloge
        self._verrou = threading.Lock()
        self._refus: dict[str, dict] = {}
        self._succes: dict[str, float] = {}

    def refus(self, fournisseur: str, statut: int, modele: str) -> None:
        with self._verrou:
            maintenant = self._horloge()
            precedent = self._refus.get(fournisseur)
            en_cours = precedent is not None and precedent["a"] > self._succes.get(fournisseur, float("-inf"))
            nombre = precedent["nombre"] + 1 if en_cours else 1
            self._refus[fournisseur] = {"statut": statut, "modele": modele, "a": maintenant, "nombre": nombre}
        if nombre == 1:
            _log.error("ALERTE_REFUS_FOURNISSEUR fournisseur=%s statut=%s modele=%s", fournisseur, statut, modele)

    def succes(self, fournisseur: str) -> None:
        with self._verrou:
            self._succes[fournisseur] = self._horloge()

    def en_cours(self, fournisseur: str, fenetre_s: float) -> dict | None:
        with self._verrou:
            r = self._refus.get(fournisseur)
            if r is None or r["a"] <= self._succes.get(fournisseur, float("-inf")):
                return None
            il_y_a = self._horloge() - r["a"]
            if il_y_a >= fenetre_s:
                return None
            return {"statut": r["statut"], "modele": r["modele"], "il_y_a_s": round(il_y_a, 1), "nombre": r["nombre"]}


REFUS = RegistreRefus()


def fenetre_refus_s() -> float:
    brut = os.environ.get("ORIENTIA_REFUS_FENETRE_S")
    return float(brut) if brut else 3600.0


def _noter_echec(compteur: "ClientCompte", e: Exception, modele: str) -> None:
    statut = getattr(e, "status_code", None)
    if isinstance(statut, int) and statut in STATUTS_REFUS:
        compteur.registre.refus(compteur.fournisseur, statut, modele)


@dataclass
class Appel:
    modele: str
    type: str                 # complete | stream | embed
    entree: int | None
    sortie: int | None
    drain_s: float | None = None
    cache: int | None = None  # tokens d'entrée servis en cache (usage.prompt_tokens_details.cached_tokens), 06/10
    # Journal par appel (ordre 2026-10-26-1100) : durée, raison de fin et jetons de raisonnement d'un `complete`.
    secondes: float | None = None
    fin: str | None = None
    raisonnement: int | None = None


@dataclass
class Releve:
    appels: list[Appel] = field(default_factory=list)
    _verrou: threading.Lock = field(default_factory=threading.Lock, repr=False)

    def ajouter(self, appel: Appel) -> None:
        with self._verrou:
            self.appels.append(appel)

    def par_modele(self) -> dict[str, dict]:
        out: dict[str, dict] = {}
        for a in self.appels:
            m = out.setdefault(a.modele, {"appels": 0, "entree": 0, "sortie": 0, "non_mesures": 0})
            m["appels"] += 1
            if a.entree is None:
                m["non_mesures"] += 1
                continue
            m["entree"] += a.entree
            m["sortie"] += a.sortie or 0
        return out

    def cache_par_modele(self) -> dict[str, int]:
        """Tokens d'entrée servis en cache, par modèle (0 quand l'API ne les détaille pas). À part de `par_modele`, dont
        la forme est lue telle quelle par le lanceur, les exports et les traces."""
        out: dict[str, int] = {}
        for a in self.appels:
            out[a.modele] = out.get(a.modele, 0) + (a.cache or 0)
        return out


def _detail(obj, bloc: str, champ: str) -> int | None:
    """`usage.<bloc>.<champ>` : le SDK garde ces blocs en dict (champs hors schéma, `UsageInfo` extra="allow")."""
    u = getattr(obj, "usage", None)
    detail = getattr(u, bloc, None) if u is not None else None
    v = getattr(detail, champ, None) if detail is not None else None
    if v is None and isinstance(detail, dict):
        v = detail.get(champ)
    return v if isinstance(v, int) else None


def _cache(obj) -> int | None:
    return _detail(obj, "prompt_tokens_details", "cached_tokens")


def _raisonnement(obj) -> int | None:
    # Même nom chez Scaleway et chez Mistral : sonde du 26/10 sur glm-5.3 et zai-glm-5-3, SDK et HTTP brut
    # (`docs/prod/mesures/journal_par_appel/sonde_raisonnement_2026-10-26.json`).
    return _detail(obj, "completion_tokens_details", "reasoning_tokens")


def _fin(obj) -> str | None:
    choix = getattr(obj, "choices", None)
    return getattr(choix[0], "finish_reason", None) if choix else None


def detail_appel(r) -> dict:
    """Jetons d'une réponse du cerveau, pour le journal par appel. `cache_cree` : seul Scaleway le rend (même sonde,
    `prompt_tokens_details.created_cache_tokens`) ; absent quand l'API ne le donne pas."""
    e, s = _usage(r)
    d = {"entree": e, "cache": _cache(r), "sortie": s, "raisonnement": _raisonnement(r), "fin": _fin(r)}
    cree = _detail(r, "prompt_tokens_details", "created_cache_tokens")
    if cree is not None:
        d["cache_cree"] = cree
    return d


def cout_facture(releve: "Releve") -> float | None:
    """Coût estimé au tarif réellement facturé : l'entrée servie en cache au tarif cache (`config.PRICES_CACHE`), le reste
    au tarif plein (`config.PRICES`). None si un modèle n'a pas de prix. Décision de Jarvis du 06/10 : les gardes des
    bancs passent sur ce chiffre ; le tarif plein reste rapporté à côté."""
    from src.eval.battery.config import PRICES, PRICES_CACHE
    total, cache = 0.0, releve.cache_par_modele()
    for modele, u in releve.par_modele().items():
        if modele not in PRICES:
            return None
        pin, pout = PRICES[modele]
        en_cache = min(cache.get(modele, 0), u["entree"])
        total += ((u["entree"] - en_cache) * pin + en_cache * PRICES_CACHE.get(modele, pin) + u["sortie"] * pout) / 1e6
    return round(total, 6)


def _usage(obj) -> tuple[int | None, int | None]:
    u = getattr(obj, "usage", None)
    if u is None:
        return None, None
    return getattr(u, "prompt_tokens", None), getattr(u, "completion_tokens", None)


class _FluxCompte:
    def __init__(self, flux, modele: str, compteur: "ClientCompte"):
        self._flux, self._modele, self._compteur = flux, modele, compteur
        self._entree = self._sortie = None

    def _lire(self, event) -> None:
        e, s = _usage(getattr(event, "data", None))
        if e is not None:
            self._entree, self._sortie = e, s

    async def __aenter__(self):
        await self._flux.__aenter__()
        return self

    def __aiter__(self):
        return self

    async def __anext__(self):
        event = await self._flux.__anext__()
        self._lire(event)
        return event

    async def __aexit__(self, exc_type, exc, tb):
        drain = None
        if exc_type is None and self._entree is None:
            t0 = time.perf_counter()
            try:
                async for event in self._flux:
                    self._lire(event)
            except Exception:  # noqa: BLE001 - un flux déjà fermé ne doit pas casser la réponse
                pass
            drain = round(time.perf_counter() - t0, 4)
        self._compteur.releve.ajouter(Appel(self._modele, "stream", self._entree, self._sortie, drain))
        return await self._flux.__aexit__(exc_type, exc, tb)


class _ChatCompte:
    def __init__(self, chat, compteur: "ClientCompte"):
        self._chat, self._compteur = chat, compteur

    def complete(self, **kw):
        t0 = time.monotonic()
        try:
            r = self._chat.complete(**kw)
        except Exception as exc:
            _noter_echec(self._compteur, exc, kw.get("model", "?"))
            raise
        self._compteur.registre.succes(self._compteur.fournisseur)
        e, s = _usage(r)
        self._compteur.releve.ajouter(Appel(kw.get("model", "?"), "complete", e, s, cache=_cache(r),
                                            secondes=round(time.monotonic() - t0, 2), fin=_fin(r),
                                            raisonnement=_raisonnement(r)))
        return r

    async def stream_async(self, **kw):
        try:
            flux = await self._chat.stream_async(**kw)
        except Exception as exc:
            _noter_echec(self._compteur, exc, kw.get("model", "?"))
            raise
        return _FluxCompte(flux, kw.get("model", "?"), self._compteur)

    def __getattr__(self, nom):
        raise AttributeError(f"chat.{nom} n'est pas compté : l'ajouter à l'enveloppe avant de jouer la prod")


class _EmbedCompte:
    def __init__(self, emb, compteur: "ClientCompte"):
        self._emb, self._compteur = emb, compteur

    def create(self, **kw):
        try:
            r = self._emb.create(**kw)
        except Exception as exc:
            _noter_echec(self._compteur, exc, kw.get("model", "?"))
            raise
        self._compteur.registre.succes(self._compteur.fournisseur)
        e, _ = _usage(r)
        self._compteur.releve.ajouter(Appel(kw.get("model", "?"), "embed", e, 0 if e is not None else None))
        return r


class ClientCompte:
    """Enveloppe du client Mistral. `nouveau_releve()` avant chaque tour ; un appel non enveloppé lève une erreur
    au lieu de passer sans être compté (un compteur qui rate un appel sous-estime sans le dire)."""

    def __init__(self, client, fournisseur: str = "mistral", registre: RegistreRefus | None = None):
        self._client = client
        # Refus réels (docs/prod/CONCEPTION-alerte-402.md) : notés sous ce fournisseur ; seul « mistral » est lu par
        # le contrôle de la clé Mistral.
        self.fournisseur = fournisseur
        self.registre = registre or REFUS
        self.chat = _ChatCompte(client.chat, self)
        self.embeddings = _EmbedCompte(client.embeddings, self)
        self.releve = Releve()

    def nouveau_releve(self) -> Releve:
        self.releve = Releve()
        return self.releve

    def __getattr__(self, nom):
        raise AttributeError(f"client.{nom} n'est pas compté : l'ajouter à l'enveloppe avant de jouer la prod")
