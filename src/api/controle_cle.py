"""Contrôle de la clé Mistral exposé par `/health` (ordre 2026-09-28-1525, lot 2 ; go de Matteo 10973).

Pourquoi : pendant la panne du 15/07, la clé Mistral était rejetée et `/health` restait vert (en-tête de l'ancien canary,
`.github/workflows/canary-answer.yml`). Le canary ne lit que `/health` : il faut donc que `/health` sache dire que la clé
est refusée.

Comment : `GET /v1/models` sur le point d'accès UE, qui ne génère rien. Sa gratuité n'est PAS établie (la documentation
de Mistral ne le dit pas explicitement ; mesure prévue : 10 appels puis lecture de la console, sur go). D'ici là, le
contrôle est **désactivé par défaut** : `ORIENTIA_CONTROLE_CLE=1` l'active. Résultat mis en cache
`ORIENTIA_CONTROLE_CLE_PERIODE_S` secondes (600 par défaut), jamais plus d'un appel par période.

Levier de falsification (règle 9) : `ORIENTIA_SABOTAGE_PROD=cle_toujours_ok` fait rendre `ok: true` même sur un 401.
"""
from __future__ import annotations

import os
import threading
import time
from typing import Callable

import httpx

URL_MODELES = "https://api.eu.mistral.ai/v1/models"


def actif() -> bool:
    return os.environ.get("ORIENTIA_CONTROLE_CLE") == "1"


def periode_s() -> float:
    brut = os.environ.get("ORIENTIA_CONTROLE_CLE_PERIODE_S")
    return float(brut) if brut else 600.0


class ControleCle:
    def __init__(self, get: Callable[..., httpx.Response] | None = None, horloge: Callable[[], float] = time.monotonic):
        self._get = get or (lambda url, headers: httpx.get(url, headers=headers, timeout=10.0))
        self._horloge = horloge
        self._verrou = threading.Lock()
        self._dernier: tuple[float, dict] | None = None
        self.appels = 0

    def etat(self) -> dict:
        """`{"actif": False}` si désactivé ; sinon `{"actif": True, "ok": bool | None, "statut", "il_y_a_s"}`."""
        if not actif():
            return {"actif": False}
        with self._verrou:
            maintenant = self._horloge()
            if self._dernier is None or maintenant - self._dernier[0] >= periode_s():
                self._dernier = (maintenant, self._mesurer())
            vu, resultat = self._dernier
            return {"actif": True, **resultat, "il_y_a_s": round(maintenant - vu, 1)}

    def _mesurer(self) -> dict:
        cle = os.environ.get("MISTRAL_API_KEY")
        if not cle:
            return {"ok": False, "statut": "cle_absente"}
        self.appels += 1
        try:
            r = self._get(URL_MODELES, headers={"Authorization": f"Bearer {cle}"})
        except httpx.HTTPError as exc:
            return {"ok": None, "statut": f"injoignable : {type(exc).__name__}"}
        if os.environ.get("ORIENTIA_SABOTAGE_PROD") == "cle_toujours_ok":
            return {"ok": True, "statut": r.status_code}
        if r.status_code == 200:
            return {"ok": True, "statut": 200}
        if r.status_code in (401, 403):
            return {"ok": False, "statut": r.status_code}
        return {"ok": None, "statut": r.status_code}
