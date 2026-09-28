"""Contrôle de la clé Mistral de `/health` : désactivé par défaut, mis en cache, rouge sur 401, levier de falsification."""
from __future__ import annotations

import httpx
import pytest

from src.api.controle_cle import ControleCle


def reponse(statut: int):
    return lambda url, headers: httpx.Response(statut, request=httpx.Request("GET", url))


@pytest.fixture(autouse=True)
def env(monkeypatch):
    monkeypatch.setenv("MISTRAL_API_KEY", "cle-factice")
    monkeypatch.delenv("ORIENTIA_SABOTAGE_PROD", raising=False)
    monkeypatch.delenv("ORIENTIA_CONTROLE_CLE_PERIODE_S", raising=False)


def test_desactive_par_defaut_aucun_appel(monkeypatch):
    monkeypatch.delenv("ORIENTIA_CONTROLE_CLE", raising=False)
    c = ControleCle(get=reponse(200))
    assert c.etat() == {"actif": False} and c.appels == 0


def test_cle_acceptee_puis_cache(monkeypatch):
    monkeypatch.setenv("ORIENTIA_CONTROLE_CLE", "1")
    t = [0.0]
    c = ControleCle(get=reponse(200), horloge=lambda: t[0])
    assert c.etat()["ok"] is True
    t[0] = 599.0
    c.etat()
    assert c.appels == 1                       # dans la période : pas de nouvel appel
    t[0] = 600.0
    c.etat()
    assert c.appels == 2


def test_cle_rejetee_rouge(monkeypatch):
    monkeypatch.setenv("ORIENTIA_CONTROLE_CLE", "1")
    assert ControleCle(get=reponse(401)).etat()["ok"] is False


def test_falsification_cle_toujours_ok(monkeypatch):
    monkeypatch.setenv("ORIENTIA_CONTROLE_CLE", "1")
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", "cle_toujours_ok")
    assert ControleCle(get=reponse(401)).etat()["ok"] is True     # le levier aveugle le contrôle : le test ci-dessus le voit


def test_injoignable_n_est_ni_vert_ni_rouge(monkeypatch):
    monkeypatch.setenv("ORIENTIA_CONTROLE_CLE", "1")

    def panne(url, headers):
        raise httpx.ConnectError("réseau coupé")
    assert ControleCle(get=panne).etat()["ok"] is None
