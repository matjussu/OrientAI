"""Éclaireur de la voie (b) (`docs/chiffres/REGLE-eclaireur-voie-b.md`, décision de Matteo 13790) : la v2r de la prod
(prompt v8) plus l'appel qui pose les jetons sur sa rédaction, à la place de la réécriture pour les chiffres
(`src/v2/pipeline.py`, `_poser_jetons` ; instrument `src/v2/pose_jetons.py`, figé).

Au démarrage, sans aucun appel payant :
- la sha de l'instrument doit être `INSTRUMENT_SHA` (règle de l'éclaireur, section 1) ;
- le client de l'appel doit envoyer `reasoning_effort: low` dans le corps de sa requête (B296 : le SDK Mistral jette
  « low » sans erreur) : témoin sur une requête capturée ;
- `demarrer()` refuse tout autre code, prompt ou base (`ATTENDU_V2R`, `src_v2_sha` de ce code relevé ci-dessous).
Contrôle d'artefacts (règle de Matteo 13779) : `arret`, après chaque conversation, vérifie le branchement et l'effort
envoyé ; l'exigence d'un appel réel porte sur la 1re conversation du banc (`garde_pose.py` du tag, appelé par `jouer.sh`).
Aucun banc payant sans go de Matteo.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
from types import SimpleNamespace

import httpx

from src.eval.multiversion.versions.v2j import PART_ERREURS_MAX, TOURS_PREVUS, V2J  # noqa: F401

SERVEUR = "https://api.scaleway.ai"
MODELE_POSE = "glm-5.3"
REGLAGES_POSE = {"reasoning_effort": "low", "max_tokens": 4000}
INSTRUMENT = Path(__file__).resolve().parents[4] / "src/v2/pose_jetons.py"
# Éclaireur du 29/10 : 51025a386f53 (commit 6f5211a7). Après B297, B298 et le retrait de la phrase relevée seule
# (rejeu hors ligne, `docs/chiffres/mesures/rejeu_voie_b/`) : 43150eec0758, à figer dans la règle du prochain éclaireur.
# Éclaireur 2 du 29/10 : 43150eec0758. Après B303 (« ((chiffre ...)) », double parenthèse) : 10888abf3ac5, à figer dans
# la règle d'un éclaireur 3.
INSTRUMENT_SHA = "10888abf3ac5"
# Relevé sur l'arbre de travail (`sha_src_v2()`) le 29/10, après le branchement de la voie (b) ; à relever de nouveau,
# et à recopier dans la règle du tag, avant le premier appel.
SRC_V2_SHA = "474a1ca7999c"


class ClientEffort:
    """Client compatible OpenAI, en HTTP brut, pour l'appel qui pose les jetons : le corps envoyé porte tous les réglages,
    `reasoning_effort` compris. Rend la forme que `pose_jetons.poser` lit ; `dernier_corps` est tracé par le pipeline."""

    def __init__(self, cle: str, transport: httpx.BaseTransport | None = None):
        self.http = httpx.Client(base_url=SERVEUR, headers={"Authorization": f"Bearer {cle}"}, transport=transport)
        self.chat = self
        self.dernier_corps: dict | None = None

    def complete(self, model, messages, timeout_ms=60_000, **reglages):
        self.dernier_corps = {"model": model, "messages": messages, **reglages}
        r = self.http.post("/v1/chat/completions", json=self.dernier_corps, timeout=timeout_ms / 1000)
        r.raise_for_status()
        j = r.json()
        u = j["usage"]
        return SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content=j["choices"][0]["message"].get("content")))],
            usage=SimpleNamespace(prompt_tokens=u["prompt_tokens"], completion_tokens=u["completion_tokens"],
                                  completion_tokens_details=u.get("completion_tokens_details") or {}))


def temoin_corps(fabrique=ClientEffort) -> None:
    """Le corps que ce client envoie porte bien les réglages de l'appel (B296), sur une requête capturée."""
    vu = {}

    def h(req):
        vu.update(json.loads(req.content))
        return httpx.Response(200, json={"id": "t", "object": "chat.completion", "created": 1, "model": MODELE_POSE,
                                         "choices": [{"index": 0, "message": {"role": "assistant", "content": "x"},
                                                      "finish_reason": "stop"}],
                                         "usage": {"prompt_tokens": 1, "completion_tokens": 1, "total_tokens": 2}})
    fabrique("x", httpx.MockTransport(h)).complete(MODELE_POSE, [{"role": "user", "content": "q"}], **REGLAGES_POSE)
    if vu.get("reasoning_effort") != REGLAGES_POSE["reasoning_effort"]:
        raise SystemExit(f"le corps envoyé ne porte pas reasoning_effort={REGLAGES_POSE['reasoning_effort']} ({vu})")


def sha_instrument() -> str:
    return hashlib.sha256(INSTRUMENT.read_bytes()).hexdigest()[:12]


class V2RB(V2J):
    nom = "v2rb"
    version_exigee = "v2r"
    attendu = "ATTENDU_V2R"         # empreintes de `src/api/v2.py` que `demarrer()` exige, `src_v2_sha` remplacé
    src_v2_sha = SRC_V2_SHA

    def __init__(self):
        from src.api import v2 as sv2
        if sha_instrument() != INSTRUMENT_SHA:
            raise SystemExit(f"instrument {sha_instrument()} : ce n'est pas l'instrument figé ({INSTRUMENT_SHA})")
        temoin_corps()
        getattr(sv2, self.attendu).update({"src_v2_sha": self.src_v2_sha})
        super().__init__()
        self._cle = os.environ["SCALEWAY_API_KEY"]

    def empreinte(self) -> dict:
        return {**super().empreinte(), "pose_jetons": {"instrument": sha_instrument(), "modele": MODELE_POSE,
                                                       "reglages": REGLAGES_POSE}}

    def _fil(self):
        client, pipeline = super()._fil()
        if getattr(pipeline, "pose_jetons", None) is None:
            cle = getattr(self, "_cle", None) or os.environ.get("SCALEWAY_API_KEY", "")
            pipeline.pose_jetons = {"client": ClientEffort(cle), "modele": MODELE_POSE, "reglages": dict(REGLAGES_POSE)}
        return client, pipeline

    @staticmethod
    def arret(tours: list[dict]) -> str | None:
        """Après chaque conversation (le lanceur est appelé conversation par conversation) : aucun levier n'a coupé l'appel,
        et tout appel fait a envoyé l'effort « low » et tracé son contrôle. Qu'une conversation n'ait aucun appel est légitime (échéance proche, aucun chiffre adossé) ;
        l'exigence d'au moins un appel réel porte sur la 1re conversation du banc (`garde_pose.py` du tag). Correction
        du 29/10 : la version d'avant exigeait un appel à chaque conversation et a arrêté l'éclaireur à V-SAN-04, dont
        l'appel avait été sauté à juste titre (« échéance proche »)."""
        a = V2J.arret(tours)
        if a or not tours:
            return a
        # Pas d'exigence de bloc ici : un tour coupé avant sa rédaction n'en a pas (V-SAN-12.0 du 29/10, 2e faux arrêt).
        # Le branchement se juge sur la 1re conversation du banc (`garde_pose.py`).
        poses = [(t.get("trace") or {}).get("pose_jetons") for t in tours]
        for x in filter(None, poses):
            if str(x.get("motif") or "").startswith("levier"):
                return f"artefact : appel coupé par un levier ({x['motif']})"
            if x.get("appel") and x.get("effort_envoye") != REGLAGES_POSE["reasoning_effort"]:
                return f"artefact : appel fait sans reasoning_effort={REGLAGES_POSE['reasoning_effort']} envoyé"
            if x.get("appel") and "ok" not in x and not x.get("repli"):
                return "artefact : appel fait sans contrôle tracé"
        return None


VERSION = V2RB
