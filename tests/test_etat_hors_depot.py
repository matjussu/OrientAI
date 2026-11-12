"""B386 : aucun test n'écrit l'état du budget dans le dépôt (`tests/conftest.py`)."""
from __future__ import annotations

from pathlib import Path

from src.api import budget, server

RACINE = Path(__file__).resolve().parents[1]


def dans_le_depot(p: Path) -> bool:
    return RACINE == p.resolve() or RACINE in p.resolve().parents


def test_le_budget_du_serveur_ecrit_hors_du_depot():
    assert not dans_le_depot(server._budget._chemin())
    assert not dans_le_depot(budget.dossier_etat())


def test_temoin_sans_la_variable_le_dossier_est_dans_le_depot(monkeypatch):
    """Le contrôle sait échouer : sans `ORIENTIA_ETAT_DIR`, hors du volume, le dossier par défaut est `data/etat/` du dépôt."""
    monkeypatch.delenv("ORIENTIA_ETAT_DIR")
    if budget.VOLUME.exists():
        return      # sur le serveur, le défaut est le volume : rien à prouver ici
    assert dans_le_depot(budget.dossier_etat())
