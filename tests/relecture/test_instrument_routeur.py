"""Gardes de l'instrument payant `docs/relecture/mesures/routeur_comptage.py` (go de Jarvis du 12/11) : elles doivent
couper, sur un coût simulé, sans aucun appel réel."""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest

CHEMIN = Path("docs/relecture/mesures/routeur_comptage.py").resolve()


@pytest.fixture()
def instrument():
    spec = importlib.util.spec_from_file_location("routeur_comptage", CHEMIN)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["routeur_comptage"] = mod
    spec.loader.exec_module(mod)
    yield mod
    sys.modules.pop("routeur_comptage", None)


def test_plafond_dur_coupe_avant_l_appel(instrument, tmp_path):
    client = instrument.Doublure()
    depense = {"usd": 0.0}
    m = instrument.Mesure(client, lambda: depense["usd"], tmp_path)
    items = [{"id": str(i), "texte": "Quelles écoles d'ingé en Bretagne ?", "attendu": "aucune"} for i in range(5)]
    depense["usd"] = instrument.PLAFOND_USD - 0.0001
    p = m.passe("P", "off", items)
    assert p["joues"] == 0 and "plafond" in p["arret"] and not client.releve.appels


def test_p1_trop_chere_arrete_tout(instrument, tmp_path, monkeypatch):
    """Le coût simulé de P1 dépasse 0,15 USD : aucune autre passe ne part, le rapport le dit, sortie 2."""
    doublure = instrument.Doublure()
    compteur = {"appels": 0}
    original = doublure.complete

    def complete(**kw):
        compteur["appels"] += 1
        return original(**kw)
    doublure.complete = complete
    monkeypatch.setattr(instrument, "Doublure", lambda: doublure)
    monkeypatch.setattr(sys, "argv", ["x", "--sec", "--sortie", str(tmp_path)])
    monkeypatch.setattr(instrument, "PLAFOND_P1_USD", -1.0)       # tout coût de P1 dépasse
    assert instrument.main() == 2
    rapport = json.loads((tmp_path / "RAPPORT.json").read_text())
    assert "P1 a coûté" in rapport["arret"] and list(rapport["passes"]) == ["P1_prod"]
    assert not (tmp_path / "P2_prod.json").exists()
