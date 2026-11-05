"""Alertes de dépense à Matteo (contrat comptes, section 5) : journal toujours, Telegram par un bot dédié en envoi seul, sans
poller, donc sans conflit avec celui de Jarvis. Une alerte qui échoue ne touche jamais au tour."""
from __future__ import annotations

import logging
import os
import threading

logger = logging.getLogger("orientia.api.alertes")


def canal() -> str:
    return "telegram" if os.environ.get("ORIENTIA_ALERTE_TELEGRAM_JETON") and os.environ.get("ORIENTIA_ALERTE_TELEGRAM_CHAT") else "journal"


def _telegram(texte: str) -> None:
    import httpx
    jeton, chat = os.environ["ORIENTIA_ALERTE_TELEGRAM_JETON"], os.environ["ORIENTIA_ALERTE_TELEGRAM_CHAT"]
    r = httpx.post(f"https://api.telegram.org/bot{jeton}/sendMessage", json={"chat_id": chat, "text": texte}, timeout=10.0)
    r.raise_for_status()


def alerter(seuil: str, texte: str) -> None:
    logger.warning("alerte %s : %s", seuil, texte)
    # Second chemin : un e-mail à Matteo, envoyé par le site (contrat comptes, section 5). Sans `CLAIRIERE_SITE_URL` : rien, comme l'avis.
    from src.api import avis
    avis.envoyer_alerte(seuil, texte)
    if canal() != "telegram":
        return

    def envoyer():
        try:
            _telegram(texte)
        except Exception as exc:  # noqa: BLE001 (le jeton peut figurer dans l'URL : seul le type de l'erreur est écrit)
            logger.error("alerte %s non envoyée : %s", seuil, type(exc).__name__)

    threading.Thread(target=envoyer, daemon=True).start()
