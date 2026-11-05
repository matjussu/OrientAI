"""Isole l'état du budget et des tours : aucun test n'écrit `data/etat/`, aucun n'hérite de la dépense d'un autre."""
from __future__ import annotations

import pytest


@pytest.fixture(autouse=True)
def _etat_comptes_isole(monkeypatch, tmp_path):
    from src.api import billet, budget, court, server
    monkeypatch.setattr(server, "_budget", budget.Budget(dossier=tmp_path / "etat", alerter=lambda *_: None))
    monkeypatch.setattr(server, "_tours", billet.RegistreTours())
    monkeypatch.setattr(server, "_resumes", court.CompteurResumes())
    monkeypatch.setattr("src.api.alertes.canal", lambda: "journal")
