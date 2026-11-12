"""Avis de fin de tour, du moteur vers le site (contrat comptes, section 4). Jamais de texte. Part à la vraie fin du tour, même si
l'élève est parti. Sans `CLAIRIERE_SITE_URL`, aucun envoi : L1 seul en prod n'a pas de base.

Levier de falsification (règle 9), `ORIENTIA_SABOTAGE_PROD`, jamais posé en prod :
- `avis_perdu` : le tour d'un élève parti n'envoie pas d'avis.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import logging
import os
import threading
import time

logger = logging.getLogger("orientia.api.avis")

CLES = ("v", "tour_id", "sujet", "fin", "court_circuit", "erreur", "secours", "sensible", "texte_envoye", "cout_usd", "version", "latence_s")
# Contrat v2 (comptage, ordre 2026-11-12-1319) : les champs de `src/relecture/comptage.py`, envoyés seulement avec
# `ORIENTIA_RELECTURE` à `comptage` ou `copie`, et seulement quand le site accepte la v2 (ordre de mise en prod : site d'abord).
CLES_V2 = CLES + ("theme", "sante_ecartee", "outils", "fiches_lues", "rien_trouve", "reformulation")
ESSAIS_S = (1.0, 5.0, 30.0)   # supposés suffisants ; le site solde en panne après 10 minutes, en faveur de l'élève


def signature(corps: str, horodatage: int, secret: str) -> str:
    return "t=%d,v1=%s" % (horodatage, hmac.new(secret.encode(), f"{horodatage}.{corps}".encode("utf-8"), hashlib.sha256).hexdigest())


def corps_avis(**champs) -> str:
    """Liste de clés fermée : rien d'autre ne peut partir, et surtout pas un texte. `v=2` : les clés du comptage en plus."""
    v = 2 if champs.get("v") == 2 else 1
    return json.dumps({"v": v, **{k: champs.get(k) for k in (CLES_V2 if v == 2 else CLES) if k != "v"}}, ensure_ascii=False,
                      sort_keys=True, separators=(",", ":"))


def _poster(url: str, corps: str, entete: str) -> int:
    import httpx
    return httpx.post(url, content=corps.encode("utf-8"), headers={"content-type": "application/json", "x-clairiere-avis": entete}, timeout=10.0).status_code


def _envoyer(url: str, corps: str, secret: str, attendre, apres=None) -> int | None:
    """Rend le statut final (None : perdu). `apres(statut)` est appelé dans le même fil, une fois : la copie d'un tour
    ne part qu'après son avis rendu 200 (contrat v2, section C)."""
    statut = _essayer(url, corps, secret, attendre)
    if apres is not None:
        try:
            apres(statut)
        except Exception:  # noqa: BLE001 (la copie ne touche jamais à l'avis)
            logger.exception("avis : suite en échec")
    return statut


def _essayer(url: str, corps: str, secret: str, attendre) -> int | None:
    tour_id = json.loads(corps)["tour_id"]
    for i, pause in enumerate((0.0, *ESSAIS_S)):
        attendre(pause)
        try:
            statut = _poster(url, corps, signature(corps, int(time.time()), secret))
        except Exception as exc:  # noqa: BLE001 (réseau : on réessaie, jamais fatal)
            logger.warning("avis %s : essai %d en échec (%s)", tour_id, i + 1, type(exc).__name__)
            continue
        # 200 traité, 404 tour inconnu, 401 signature fausse, 400 corps refusé (contrat v2, O2) : réessayer n'y changerait rien.
        if statut in (200, 400, 401, 404):
            if statut != 200:
                logger.warning("avis %s : refus %d", tour_id, statut)
            return statut
    logger.error("avis %s : perdu après %d essais", tour_id, len(ESSAIS_S) + 1)
    return None


def envoyer_alerte(seuil: str, texte: str, synchrone: bool = False) -> bool:
    """Même signature que l'avis. Un seul essai : le journal et Telegram gardent l'alerte si le site ne répond pas."""
    site, secret = os.environ.get("CLAIRIERE_SITE_URL"), os.environ.get("CLAIRIERE_AVIS_SECRET")
    if not site or not secret:
        return False
    corps = json.dumps({"seuil": seuil, "texte": texte}, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    url = f"{site.rstrip('/')}/api/v1/moteur/alerte"

    def partir():
        try:
            _poster(url, corps, signature(corps, int(time.time()), secret))
        except Exception as exc:  # noqa: BLE001 (une alerte qui échoue ne touche jamais au tour)
            logger.warning("alerte %s non transmise au site : %s", seuil, type(exc).__name__)

    if synchrone:
        partir()
    else:
        threading.Thread(target=partir, daemon=True).start()
    return True


def envoyer(attendre=time.sleep, synchrone: bool = False, apres=None, **champs) -> bool:
    """Rend vrai si un envoi est lancé. `apres(statut)` : voir `_envoyer`."""
    site, secret = os.environ.get("CLAIRIERE_SITE_URL"), os.environ.get("CLAIRIERE_AVIS_SECRET")
    if not site or not secret:
        return False
    url = f"{site.rstrip('/')}/api/v1/moteur/avis"
    corps = corps_avis(**champs)
    if synchrone:
        _envoyer(url, corps, secret, attendre, apres)
    else:
        threading.Thread(target=_envoyer, args=(url, corps, secret, attendre, apres), daemon=True).start()
    return True
