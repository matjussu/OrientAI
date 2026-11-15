"""Appels courts au modèle pour le site : titre et résumé (contrat comptes, section 5).

Le site appelait Mistral en direct, sans identité ni limite (`route.ts`, /v1/titre et /v1/summarize, lu le 03/11). Ils passent ici
pour que le coût entre dans le budget, et qu'un titre exige un tour réellement lancé. Même modèle, même point d'accès UE.
"""
from __future__ import annotations

import os
import threading
from collections import defaultdict

import re

from pydantic import BaseModel, ConfigDict, Field, model_validator

from src.rag.models import MISTRAL_SMALL

MODELE_COURT = MISTRAL_SMALL
TIMEOUT_MS = 20_000
RESUMES_PAR_JOUR = 5   # supposé : un élève résume une conversation pour un rendez-vous, pas une rafale


class CourtRequest(BaseModel):
    model_config = ConfigDict(extra="ignore")

    usage: str = Field(pattern=r"^(titre|resume|memoire)$")
    systeme: str | None = Field(default=None, min_length=1, max_length=8_000)
    # 20 messages de 8 000 caractères, la borne du résumé côté site (`SummarizeInputSchema`).
    texte: str | None = Field(default=None, min_length=1, max_length=170_000)
    max_tokens: int = Field(default=350, ge=1, le=350)
    # Usage `memoire` (CONTRAT-memoire v1.5, section 6) : consigne du moteur ; les questions de l'élève et les noms des
    # formations citées, jamais les réponses de Claire.
    messages_eleve: list[str] | None = Field(default=None, min_length=1, max_length=20)
    formations: list[str] | None = Field(default=None, max_length=10)

    @model_validator(mode="after")
    def _forme_de_l_usage(self):
        if self.usage == "memoire":
            if not self.messages_eleve or any(len(m) > 500 for m in self.messages_eleve) \
                    or any(len(f) > 120 for f in self.formations or []):
                raise ValueError("usage memoire : 1 à 20 messages de 500 caractères, 10 formations de 120")
        elif self.systeme is None or self.texte is None:
            raise ValueError(f"usage {self.usage} : `systeme` et `texte` requis")
        return self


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


# ── Usage `memoire` (CONTRAT-memoire v1.5, section 6 ; PLAN-MOTEUR 6) ─────────────────────────────────────────────────
MAX_RESUME = 240
_NOMBRE = re.compile(r"\d+(?:[.,]\d+)?")
# Une phrase qui commence par un pronom : la consigne dit « l'utilisateur », jamais « il » ni « elle » (Matteo 15426, après
# le résumé de C1 du jeu réel du scénario, « Il cherchait... », results/memoire/2026-11-14_scenario_reel/trace.json).
_PRONOM = re.compile(r"(?:^|[.!?…]\s+)(?:Il|Elle|Ils|Elles)\b")


def _resume_libre() -> bool:
    return os.environ.get("ORIENTIA_SABOTAGE_MEMOIRE") == "resume_libre"     # levier de falsification, jamais en prod


def resumer_memoire(messages: list[str], formations: list[str]) -> tuple[str | None, float | None]:
    """Le résumé d'une conversation passée pour la mémoire. `None` si l'entrée ou la sortie touche le lexique santé, si la
    sortie porte un chiffre absent des messages de l'élève, si une de ses phrases commence par Il, Elle, Ils ou Elles, ou si
    le modèle n'a rien rendu d'utilisable. Une entrée qui touche la santé ne part jamais au modèle (aucun coût)."""
    from src.api.memoire_sante import touche_la_sante
    from src.v2.memoire import TEXTES
    libre = _resume_libre()
    if not libre and any(touche_la_sante(m) for m in messages):
        return None, 0.0
    texte = "Messages de l'élève :\n" + "\n".join(f"- {m}" for m in messages)
    if formations:
        texte += "\n\nFormations dont on a parlé :\n" + "\n".join(f"- {f}" for f in formations)
    sortie, cout = appeler(TEXTES["resume"], texte, 120)
    sortie = (sortie or "").strip()
    if libre:
        return sortie or None, cout
    dits = {n.replace(",", ".") for m in messages for n in _NOMBRE.findall(m)}
    if (not sortie or sortie == "RIEN" or len(sortie) > MAX_RESUME or touche_la_sante(sortie)
            or any(n.replace(",", ".") not in dits for n in _NOMBRE.findall(sortie)) or _PRONOM.search(sortie)):
        return None, cout
    return sortie, cout


class ResumesMemoire:
    """Un résumé par dernier tour d'une conversation (409 au second appel pour le même `tour_id`, comme le titre). En
    mémoire, borné : un redémarrage l'oublie, le budget reste la borne."""

    def __init__(self, maximum: int = 20_000):
        self._vus: dict = {}
        self._max = maximum
        self._verrou = threading.Lock()

    def prendre(self, tour_id: str) -> bool:
        with self._verrou:
            if tour_id in self._vus:
                return False
            self._vus[tour_id] = True
            while len(self._vus) > self._max:
                self._vus.pop(next(iter(self._vus)))
            return True
