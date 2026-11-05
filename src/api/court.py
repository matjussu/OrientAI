"""Appels courts au modèle pour le site : titre et résumé (contrat comptes, section 5).

Le site appelait Mistral en direct, sans identité ni limite (`route.ts`, /v1/titre et /v1/summarize, lu le 03/11). Ils passent ici
pour que le coût entre dans le budget, et qu'un titre exige un tour réellement lancé. Même modèle, même point d'accès UE.
"""
from __future__ import annotations

import os
import threading
from collections import defaultdict

from pydantic import BaseModel, ConfigDict, Field

from src.rag.models import MISTRAL_SMALL

MODELE_COURT = MISTRAL_SMALL
TIMEOUT_MS = 20_000
RESUMES_PAR_JOUR = 5   # supposé : un élève résume une conversation pour un rendez-vous, pas une rafale


class CourtRequest(BaseModel):
    model_config = ConfigDict(extra="ignore")

    usage: str = Field(pattern=r"^(titre|resume)$")
    systeme: str = Field(min_length=1, max_length=8_000)
    # 20 messages de 8 000 caractères, la borne du résumé côté site (`SummarizeInputSchema`).
    texte: str = Field(min_length=1, max_length=170_000)
    max_tokens: int = Field(default=350, ge=1, le=350)


def appeler(systeme: str, texte: str, max_tokens: int) -> tuple[str, float | None]:
    from mistralai.client import Mistral

    from src.api.v2 import cout_usd
    from src.v2.pipeline import SERVEUR

    cle = os.environ.get("MISTRAL_API_KEY")
    if not cle:
        raise RuntimeError("MISTRAL_API_KEY absente")
    r = Mistral(api_key=cle, server_url=SERVEUR, timeout_ms=TIMEOUT_MS).chat.complete(
        model=MODELE_COURT, temperature=0.2, max_tokens=max_tokens,
        messages=[{"role": "system", "content": systeme}, {"role": "user", "content": texte}])
    usage = getattr(r, "usage", None)
    cout = cout_usd({MODELE_COURT: {"entree": usage.prompt_tokens or 0, "sortie": usage.completion_tokens or 0}}) if usage else None
    return r.choices[0].message.content or "", cout


class CompteurResumes:
    """En mémoire, remis à zéro par jour et au redémarrage : le budget reste la borne."""

    def __init__(self):
        self._par_sujet: dict = defaultdict(int)
        self._jour: str | None = None
        self._verrou = threading.Lock()

    def prendre(self, sujet: str, jour: str, maximum: int = RESUMES_PAR_JOUR) -> bool:
        with self._verrou:
            if jour != self._jour:
                self._par_sujet.clear()
                self._jour = jour
            if self._par_sujet[sujet] >= maximum:
                return False
            self._par_sujet[sujet] += 1
            return True
