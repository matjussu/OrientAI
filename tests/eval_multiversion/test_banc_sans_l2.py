"""Banc commun chez Mistral (31/10, Matteo 13923, option (a) de Jarvis) : L2 éteinte sur les deux bras par le levier de
banc `ORIENTIA_BANC_SANS_L2` (`versions/v2j.py`, hors de `src/v2`). Mistral refuse l'effort « none » que L2 envoie à la
réécriture des seuls chiffres (sonde du 26/10, `docs/vitesse/lot1/sondes/repli_mistral.json`, réponse reproduite ici).

Témoin, hors ligne : on joue `Pipeline._appel` avec l'effort que le pipeline choisirait pour cette réécriture, et un faux
client qui répond comme Mistral (400 sur « none ») ; sans le levier la réécriture rougit en 400, avec le levier aucun
effort n'est envoyé. Et la trace du banc porte le plafond par appel relevé (`banc_plafond_appel_ms`), exigé par
`garde_banc_mistral.py` dès le 1er tour.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

import src.v2.pipeline as P
from src.eval.multiversion.versions import v2j

SONDE = Path(__file__).resolve().parents[2] / "docs/vitesse/lot1/sondes/repli_mistral.json"


class _Refus400(BaseException):
    """Sort de `_appel` sans ses nouvelles tentatives (qui attrapent `Exception`)."""


class _CommeMistral:
    """Répond comme `zai-glm-5-3` chez Mistral le 26/10 : 400 sur « none »."""
    def __init__(self):
        self.envoyes = []
        self.refus = next(a["erreur"] for a in json.loads(SONDE.read_text(encoding="utf-8"))["appels"]
                          if a.get("reasoning_effort") == "none")

    @property
    def chat(self):
        return self

    def complete(self, **kw):
        self.envoyes.append(kw.get("reasoning_effort"))
        if kw.get("reasoning_effort") == "none":
            raise _Refus400(self.refus)
        raise _Refus400("arrêt du témoin après l'envoi (aucun effort refusé)")


class _Pipeline:
    catalogue, reasoning_effort, plafond_sortie, modele, echeance_s = [], None, None, "zai-glm-5-3", 600

    def __init__(self):
        self.client, self.horloge, self._fin_tour = _CommeMistral(), (lambda: 0.0), None
        self.reecriture_chiffres_effort = "none"         # ce que `src/api/v2.py` pose pour la v2u

    def reecrire(self) -> str:
        """L'appel de réécriture des seuls chiffres, avec l'effort que le pipeline lui donnerait (pipeline.py, L2)."""
        self._fin_tour = self.horloge() + self.echeance_s
        with pytest.raises(_Refus400) as e:
            P.Pipeline._appel(self, [{"role": "user", "content": "x"}], False, {"appels_modele": []},
                              effort=self.reecriture_chiffres_effort)
        return str(e.value)


def test_la_sonde_du_26_10_porte_le_refus():
    assert "400" in _CommeMistral().refus and "'none' is not supported" in _CommeMistral().refus


def test_sans_levier_la_reecriture_rougit_en_400_chez_mistral(monkeypatch):
    monkeypatch.delenv("ORIENTIA_BANC_SANS_L2", raising=False)
    p = _Pipeline()
    v2j.appliquer_sans_l2(p)
    assert "400" in p.reecrire() and p.client.envoyes == ["none"]


def test_avec_levier_aucun_effort_n_est_envoye(monkeypatch):
    monkeypatch.setenv("ORIENTIA_BANC_SANS_L2", "1")
    p = _Pipeline()
    v2j.appliquer_sans_l2(p)
    assert p.reecriture_chiffres_effort is None
    assert "400" not in p.reecrire() and p.client.envoyes == [None]


def test_la_trace_porte_le_plafond_par_appel(monkeypatch):
    monkeypatch.setattr(P, "TIMEOUT_MS", 120_000)
    monkeypatch.setenv("ORIENTIA_BANC_ECHEANCE_S", "600")
    p, trace = _Pipeline(), {}
    v2j.appliquer_echeance_longue(p)
    v2j.marquer_plafond(trace)
    assert trace["banc_plafond_appel_ms"] == 600_000
    monkeypatch.setattr(P, "TIMEOUT_MS", 120_000)
    v2j.marquer_plafond(trace)
    assert trace["banc_plafond_appel_ms"] == 120_000          # la marque lit le plafond réel, pas une constante
