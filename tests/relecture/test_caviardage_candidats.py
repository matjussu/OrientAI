"""Caviardage, piste 1 : question fermée sur des candidats proposés par le code. Hors ligne (doublure)."""
from __future__ import annotations

import json
from types import SimpleNamespace

import pytest

from src.relecture.caviardage_candidats import candidats, caviarder_par_candidats, lire


class Doublure:
    def __init__(self, decide):
        self.decide, self.recus = decide, []
        self.chat = self

    def complete(self, **kw):
        self.recus.append(kw)
        corps = kw["messages"][-1]["content"]
        lignes = [l for l in corps.split("CANDIDATS :\n", 1)[1].splitlines() if l.strip()]
        decisions = []
        for i, l in enumerate(lignes, 1):
            texte = l.split("« ", 1)[1].split(" »", 1)[0]
            e = self.decide(texte)
            decisions.append({"id": i, "retirer": bool(e), **({"etiquette": e} if e else {})})
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=json.dumps({"decisions": decisions})))])


@pytest.fixture(autouse=True)
def _propre(monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_RELECTURE", raising=False)


Q = "slt jsui en alternance o superprix du centre, et ma copine marine vise le BTS MCO au lycée Fermat"


def test_les_candidats_couvrent_ce_que_les_regles_ratent():
    vus = [Q[a:b] for a, b in candidats(Q)]
    assert any("superprix" in v for v in vus) and "marine" in vus


def test_aucun_candidat_ne_porte_une_etiquette_deja_posee():
    t = "je m'appelle [prénom] [nom] et je vise Sciences Po"
    assert all("[" not in t[a:b] for a, b in candidats(t))


def test_seuls_les_oui_du_modele_sont_retires_et_la_reponse_suit():
    d = Doublure(lambda t: "employeur" if "superprix" in t else ("prenom" if t == "marine" else None))
    c, ok = caviarder_par_candidats(d, "m", Q, "Marine peut viser le BTS MCO au lycée Fermat.")
    assert ok and "superprix" not in c.question and "marine" not in c.question.split()
    assert c.reponse.startswith("[prénom]") and "lycée Fermat" in c.question and "BTS MCO" in c.reponse


@pytest.mark.parametrize("brut", [
    '{"decisions": [{"id": 99, "retirer": true, "etiquette": "prenom"}]}',      # numéro inconnu
    '{"decisions": [{"id": 1, "retirer": true, "etiquette": "ville"}]}',        # étiquette hors liste
    '{"decisions": [{"id": 1, "retirer": "oui", "etiquette": "prenom"}]}',      # booléen mal typé
    "pas du json", "[]",
])
def test_lecture_stricte(brut):
    assert lire(brut, 3) == {}


def test_sans_candidat_aucun_appel():
    d = Doublure(lambda t: None)
    caviarder_par_candidats(d, "m", "quelles licences de droit pour un bac général ?", None)
    assert not d.recus


def test_panne_rend_les_regles_et_le_dit():
    class Panne:
        chat = None

        def __init__(self):
            self.chat = self

        def complete(self, **kw):
            raise OSError("réseau")
    c, ok = caviarder_par_candidats(Panne(), "m", Q)
    assert not ok and "superprix" in c.question


def test_falsification_candidats_ignores(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_RELECTURE", "candidats_ignores")
    c, ok = caviarder_par_candidats(Doublure(lambda t: "employeur" if "superprix" in t else None), "m", Q)
    assert ok and "superprix" in c.question
