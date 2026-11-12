"""Passage du modèle après les règles du caviardage : le modèle liste, le code vérifie et retire. Hors ligne (doublure)."""
from __future__ import annotations

import json
from types import SimpleNamespace

import pytest

from src.relecture.caviardage_modele import caviarder_avec_modele, lire

Q = "slt c'est lou, jsuis au bahut a coté, le lycée des Pins, et j'aimerais une prépa au lycée Fermat"
R = "Lou, depuis le lycée des Pins, la prépa du lycée Fermat est accessible."
LISTE = {"retirer": [{"texte": "lou", "etiquette": "prenom"}, {"texte": "lycée des Pins", "etiquette": "etablissement"}]}


class Doublure:
    def __init__(self, contenu):
        self.contenu, self.recus = contenu, []
        self.chat = self

    def complete(self, **kw):
        self.recus.append(kw)
        if isinstance(self.contenu, Exception):
            raise self.contenu
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=self.contenu))])


@pytest.fixture(autouse=True)
def _propre(monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_RELECTURE", raising=False)


def test_le_modele_liste_le_code_retire_des_deux_cotes():
    c, ok = caviarder_avec_modele(Doublure(json.dumps(LISTE)), "m", Q, R)
    assert ok and "lou" not in c.question.split() and "Pins" not in c.question and "Pins" not in c.reponse
    assert c.reponse.startswith("[prénom],") and "lycée Fermat" in c.question and "lycée Fermat" in c.reponse
    assert c.retraits["prenom"] == 2 and c.retraits["etablissement"] == 2


def test_le_modele_recoit_le_texte_deja_passe_aux_regles():
    d = Doublure('{"retirer": []}')
    caviarder_avec_modele(d, "m", "mon mail lea@exemple.fr, je suis Léa", None)
    envoye = d.recus[0]["messages"][1]["content"]
    assert "lea@exemple.fr" not in envoye and "[e-mail]" in envoye


@pytest.mark.parametrize("brut", [
    json.dumps({"retirer": [{"texte": "inventé", "etiquette": "nom"}]}),                 # pas dans le texte
    json.dumps({"retirer": [{"texte": "lycée Fermat", "etiquette": "ville"}]}),          # étiquette hors liste
    json.dumps({"retirer": [{"texte": "[prénom]", "etiquette": "prenom"}]}),             # étiquette déjà posée
    json.dumps({"retirer": [{"texte": "Claire", "etiquette": "prenom"}]}),
    "pas du json", "[]",
])
def test_ce_qui_est_ignore(brut):
    assert lire(brut, ["Bonjour Claire, [prénom] vise le lycée Fermat"]) == []


def test_panne_rend_les_regles_et_le_dit():
    c, ok = caviarder_avec_modele(Doublure(OSError("réseau")), "m", Q, R)
    assert not ok and "lycée des Pins" in c.question


def test_falsification_modele_ignore(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_RELECTURE", "modele_ignore")
    c, ok = caviarder_avec_modele(Doublure(json.dumps(LISTE)), "m", Q, R)
    assert ok and "lycée des Pins" in c.question
