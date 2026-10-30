"""Échéance longue du banc (chantier vitesse, arrêt de l'éclaireur L3 du 30/10) : `ORIENTIA_BANC_ECHEANCE_S` doit relever
le délai du TOUR et aussi le plafond de CHAQUE appel au cerveau (`src/v2/pipeline.py`, `min(reste, TIMEOUT_MS)`).
Avant ce levier, le délai du tour passait à 600 s mais chaque appel restait coupé à 120 s : 11 tours sur 38 coupés à
l'éclaireur L3 (`results/multiversion/2026-10-30_eclaireur_l3/ARRET.md`).

Témoin, hors ligne : on joue `Pipeline._appel` avec un faux client qui relève le `timeout_ms` envoyé ; un appel qui
durerait 130 s doit être coupé sans le levier (rouge) et passer avec.
"""
from __future__ import annotations

import pytest

import src.v2.pipeline as P
from src.eval.multiversion.versions import v2j

APPEL_LENT_MS = 130_000


class _Releve(BaseException):
    """Sort de `_appel` sans passer par ses nouvelles tentatives (qui attrapent `Exception`)."""


class _Client:
    def __init__(self):
        self.timeouts = []

    @property
    def chat(self):
        return self

    def complete(self, **kw):
        self.timeouts.append(kw.get("timeout_ms"))
        raise _Releve()


class _Pipeline:
    """Le strict nécessaire à `Pipeline._appel` jusqu'à l'appel du client."""
    catalogue, reasoning_effort, plafond_sortie, modele = [], None, None, "glm-5.3"

    def __init__(self, echeance_s: float):
        self.client, self.echeance_s = _Client(), echeance_s
        self.horloge = lambda: 0.0
        self._fin_tour = None

    def appel(self) -> int:
        self._fin_tour = self.horloge() + self.echeance_s
        with pytest.raises(_Releve):
            P.Pipeline._appel(self, [{"role": "user", "content": "x"}], False, {"appels_modele": []})
        return self.client.timeouts[-1]


@pytest.fixture
def plafond_restaure(monkeypatch):
    monkeypatch.setattr(P, "TIMEOUT_MS", 120_000)       # monkeypatch le remet à la fin, levier posé ou non
    yield


def test_sans_levier_un_appel_de_130_s_est_coupe(plafond_restaure, monkeypatch):
    monkeypatch.delenv("ORIENTIA_BANC_ECHEANCE_S", raising=False)
    p = _Pipeline(echeance_s=600)
    v2j.appliquer_echeance_longue(p)
    assert p.echeance_s == 600
    assert p.appel() < APPEL_LENT_MS                     # le délai du tour seul ne suffit pas : 120 s par appel


def test_avec_levier_un_appel_de_130_s_passe(plafond_restaure, monkeypatch):
    monkeypatch.setenv("ORIENTIA_BANC_ECHEANCE_S", "600")
    p = _Pipeline(echeance_s=120)
    v2j.appliquer_echeance_longue(p)
    assert p.echeance_s == 600.0
    assert p.appel() >= APPEL_LENT_MS
    assert P.TIMEOUT_MS == 600_000


def test_le_levier_ne_touche_pas_l_empreinte():
    """Le levier vit hors de `src/v2` : l'empreinte du code joué (`sha_src_v2`) ne lit que `src/v2`."""
    import inspect
    assert "src/v2/" not in inspect.getsourcefile(v2j.appliquer_echeance_longue).replace("\\", "/")
