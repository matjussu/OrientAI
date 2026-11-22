"""`/health` dit l'état de la mémoire de l'élève (CONTRAT-memoire v1.4, 3.2 ; PLAN-MOTEUR 7) : ce qui est servi, pas ce qui
est demandé, et en dernière clé pour ne pas déplacer ce que cherchent les moniteurs externes."""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from src.api import server


def _sante(monkeypatch, **env) -> dict:
    for nom in ("ORIENTIA_MEMOIRE", "ORIENTIA_RELECTURE", "CLAIRIERE_MEMOIRE_SECRET"):
        monkeypatch.delenv(nom, raising=False)
    for nom, val in env.items():
        monkeypatch.setenv(nom, val)
    monkeypatch.setattr(server, "_v2", None)
    monkeypatch.setattr(server, "_v2_raison", "test")
    return TestClient(server.app).get("/health").json()


def test_memoire_derniere_cle(monkeypatch):
    # Après `memoire`, seul le bloc de la reprise (contrat de reprise, 2), ajouté depuis.
    # `fiche_ecole` (ordre 2026-11-21-1625) ajouté en dernier, même convention.
    assert list(_sante(monkeypatch))[-3:] == ["memoire", "reprise", "fiche_ecole"]


def test_memoire_coupee_par_defaut(monkeypatch):
    assert _sante(monkeypatch)["memoire"] == {"etat": "off", "effectif": False, "anomalie": None, "secret": False}


def test_memoire_allumee_avec_comptage(monkeypatch):
    m = _sante(monkeypatch, ORIENTIA_MEMOIRE="on", ORIENTIA_RELECTURE="comptage", CLAIRIERE_MEMOIRE_SECRET="s")["memoire"]
    assert m == {"etat": "on", "effectif": True, "anomalie": None, "secret": True}


@pytest.mark.parametrize("env", [{"ORIENTIA_MEMOIRE": "on"}, {"ORIENTIA_MEMOIRE": "on", "ORIENTIA_RELECTURE": "off"},
                                 {"ORIENTIA_MEMOIRE": "allumee", "ORIENTIA_RELECTURE": "copie"}])
def test_memoire_coupee_se_dit(monkeypatch, env):
    m = _sante(monkeypatch, **env)["memoire"]
    assert m["effectif"] is False and m["anomalie"]
