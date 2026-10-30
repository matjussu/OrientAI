"""Contrôle de la clé Mistral exposé par `/health` (ordre 2026-09-28-1525, lot 2 ; go de Matteo 10973).

Pourquoi : pendant la panne du 15/07, la clé Mistral était rejetée et `/health` restait vert (en-tête de l'ancien canary,
`.github/workflows/canary-answer.yml`). Le canary ne lit que `/health` : il faut donc que `/health` sache dire que la clé
est refusée.

Comment : `GET /v1/models` sur le point d'accès UE, qui ne génère rien. Sa gratuité n'est PAS établie (la documentation
de Mistral ne le dit pas explicitement ; mesure prévue : 10 appels puis lecture de la console, sur go). D'ici là, le
contrôle est **désactivé par défaut** : `ORIENTIA_CONTROLE_CLE=1` l'active. Résultat mis en cache
`ORIENTIA_CONTROLE_CLE_PERIODE_S` secondes (600 par défaut), jamais plus d'un appel par période.

Levier de falsification (règle 9) : `ORIENTIA_SABOTAGE_PROD=cle_toujours_ok` fait rendre `ok: true` même sur un 401.

Refus de paiement (402, `docs/prod/CONCEPTION-alerte-402.md`, 30/10) : `GET /v1/models` ne génère rien et ne dit pas
qu'un plafond de dépense est atteint (constat de Jarvis du 29/10, non remesuré). Deux sources s'ajoutent :
- les refus réels (401, 402, 403) que l'enveloppe de comptage a vus sur un appel de la prod, tant qu'aucun succès ne
  les a suivis (`comptage.REFUS`, fenêtre `ORIENTIA_REFUS_FENETRE_S`) ;
- avec `ORIENTIA_CONTROLE_CLE_SONDE=1`, l'embedding d'un mot à chaque mesure (payant, quelques jetons).
Levier : `ORIENTIA_SABOTAGE_PROD=refus_ignores` fait ignorer ces deux sources.
"""
from __future__ import annotations

import os
import threading
import time
from typing import Callable

import httpx

URL_MODELES = "https://api.eu.mistral.ai/v1/models"
URL_EMBED = "https://api.eu.mistral.ai/v1/embeddings"
MODELE_SONDE = "mistral-embed-2312"      # le modèle d'embedding de la prod (src/v2/connaissance.py, MODELE_EMBED)
REFUS = (401, 402, 403)


def actif() -> bool:
    return os.environ.get("ORIENTIA_CONTROLE_CLE") == "1"


def sonde_active() -> bool:
    return os.environ.get("ORIENTIA_CONTROLE_CLE_SONDE") == "1"


def periode_s() -> float:
    brut = os.environ.get("ORIENTIA_CONTROLE_CLE_PERIODE_S")
    return float(brut) if brut else 600.0


def _sabote_refus() -> bool:
    return os.environ.get("ORIENTIA_SABOTAGE_PROD") == "refus_ignores"


class ControleCle:
    def __init__(self, get: Callable[..., httpx.Response] | None = None, horloge: Callable[[], float] = time.monotonic,
                 post: Callable[..., httpx.Response] | None = None, registre=None):
        self._get = get or (lambda url, headers: httpx.get(url, headers=headers, timeout=10.0))
        self._post = post or (lambda url, headers, json: httpx.post(url, headers=headers, json=json, timeout=10.0))
        self._horloge = horloge
        self._verrou = threading.Lock()
        self._dernier: tuple[float, dict] | None = None
        self._registre = registre
        self.appels = 0
        self.sondes = 0

    def etat(self) -> dict:
        """`{"actif": False}` si désactivé ; sinon `{"actif": True, "ok": bool | None, "statut", "il_y_a_s",
        "refus_reel", "sonde"}`. `actif` puis `ok` restent en tête : le moniteur externe cherche leur sous-chaîne."""
        if not actif():
            return {"actif": False}
        with self._verrou:
            maintenant = self._horloge()
            if self._dernier is None or maintenant - self._dernier[0] >= periode_s():
                self._dernier = (maintenant, self._mesurer())
            vu, resultat = self._dernier
            etat = {"actif": True, **resultat, "il_y_a_s": round(maintenant - vu, 1)}
        etat.setdefault("sonde", None)
        etat["refus_reel"] = None if _sabote_refus() else self._refus_reel()
        if etat["refus_reel"]:
            etat["ok"], etat["statut"] = False, etat["refus_reel"]["statut"]
        return {k: etat[k] for k in ("actif", "ok", "statut", "il_y_a_s", "refus_reel", "sonde")}

    def _refus_reel(self) -> dict | None:
        from src.eval.multiversion import comptage
        registre = self._registre or comptage.REFUS
        return registre.en_cours("mistral", comptage.fenetre_refus_s())

    def _sonder(self, cle: str) -> dict:
        """Embedding d'un mot : seul appel qui voit un plafond de dépense sans élève (payant, quelques jetons)."""
        self.sondes += 1
        try:
            r = self._post(URL_EMBED, headers={"Authorization": f"Bearer {cle}"},
                           json={"model": MODELE_SONDE, "input": ["ok"]})
        except httpx.HTTPError as exc:
            return {"statut": f"injoignable : {type(exc).__name__}"}
        return {"statut": r.status_code}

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
        if r.status_code in (401, 403):
            return {"ok": False, "statut": r.status_code}
        if r.status_code != 200:
            return {"ok": None, "statut": r.status_code}
        if not sonde_active():
            return {"ok": True, "statut": 200}
        sonde = self._sonder(cle)
        if sonde["statut"] in REFUS and not _sabote_refus():
            return {"ok": False, "statut": sonde["statut"], "sonde": sonde}
        return {"ok": True, "statut": 200, "sonde": sonde}
