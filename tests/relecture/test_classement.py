"""Classement séparé (ordre 2026-11-12-1319, décision (c) de Jarvis) et gardes de son instrument payant. Hors ligne."""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from src.relecture import classement

CHEMIN = Path("docs/relecture/mesures/classement_separe.py").resolve()


class Doublure:
    def __init__(self, contenu):
        self.contenu, self.recus = contenu, []
        self.chat = self

    def complete(self, **kw):
        self.recus.append(kw)
        if isinstance(self.contenu, Exception):
            raise self.contenu
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=self.contenu))])


def test_src_v2_a_l_octet_d_origin_main():
    """Le filtre de la prod n'est pas touché : la fusion ne change pas l'empreinte du cerveau servi."""
    from src.api import v2 as sv2
    assert sv2.sha_src_v2() == sv2.ATTENDU_V2V["src_v2_sha"]


@pytest.mark.parametrize("brut, attendu", [
    ('{"theme": "comparer", "sante": false, "reformulation": true}', ("comparer", False, True)),
    ('{"theme": "sante", "sante": "false", "reformulation": 1}', (None, None, None)),
    ('{"theme": "bourses", "sante": true}', ("bourses", True, None)),
    ("pas du json", (None, None, None)),
    ("[1, 2]", (None, None, None)),
])
def test_lecture_stricte(brut, attendu):
    r = classement.lire(brut)
    assert (r["theme"], r["sante"], r["reformulation"]) == attendu


def test_un_appel_avec_le_precedent():
    d = Doublure('{"theme": "choisir", "sante": false, "reformulation": true}')
    r = classement.classer(d, "m", "non je voulais dire en prépa", "les écoles d'ingé ?")
    msgs = d.recus[0]["messages"]
    assert msgs[0]["content"] == classement.CONSIGNE and "les écoles d'ingé ?" in msgs[1]["content"]
    assert d.recus[0]["temperature"] == 0.0 and r["reformulation"] is True


def test_panne_rend_trois_none():
    assert classement.classer(Doublure(OSError("réseau")), "m", "x") == {"theme": None, "sante": None, "reformulation": None}


def test_tous_les_themes_dans_la_consigne():
    for t in classement.THEMES:
        assert f"- {t} :" in classement.CONSIGNE


@pytest.mark.parametrize("brut, etat, anomalie", [(None, "off", False), ("", "off", False), ("copie", "copie", False),
                                                  ("on", "off", True)])
def test_etat(monkeypatch, brut, etat, anomalie):
    if brut is None:
        monkeypatch.delenv("ORIENTIA_RELECTURE", raising=False)
    else:
        monkeypatch.setenv("ORIENTIA_RELECTURE", brut)
    e = classement.etat_relecture()
    assert e["etat"] == etat and (e["anomalie"] is not None) is anomalie


@pytest.fixture()
def instrument():
    spec = importlib.util.spec_from_file_location("classement_separe", CHEMIN)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["classement_separe"] = mod
    spec.loader.exec_module(mod)
    yield mod
    sys.modules.pop("classement_separe", None)


def test_plafond_dur_coupe_avant_l_appel(instrument, tmp_path):
    client = instrument.Doublure()
    m = instrument.Mesure(client, lambda: instrument.PLAFOND_USD - 0.0001, "m", tmp_path)
    p = m.passe("P", [{"id": "1", "texte": "x"}])
    assert p["joues"] == 0 and "plafond" in p["arret"] and not client.releve.appels


def test_p1_trop_chere_arrete_tout(instrument, tmp_path, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["x", "--sec", "--sortie", str(tmp_path)])
    monkeypatch.setattr(instrument, "PLAFOND_P1_USD", -1.0)
    assert instrument.main() == 2
    rapport = json.loads((tmp_path / "RAPPORT.json").read_text())
    assert "P1 a coûté" in rapport["arret"] and list(rapport["passes"]) == ["P1_themes"]
    assert not (tmp_path / "P2_reformulations.json").exists()
