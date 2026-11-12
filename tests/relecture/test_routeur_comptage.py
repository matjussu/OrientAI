"""Routeur étendu pour le comptage (ordre 2026-11-12-1319, décision de Matteo 15221). Hors ligne : le modèle de filtre est
une doublure qui garde les messages reçus.

La garantie qui porte la fusion : avec `ORIENTIA_RELECTURE` absente, `off` ou inconnue, le filtre reçoit la consigne de
la prod à l'octet. Son empreinte est celle d'`origin/main` 758e27c7 (relevée le 12/11 sur une copie jetable par
`git archive`). Levier : `ORIENTIA_SABOTAGE_ROUTEUR=consigne_etendue_partout`.
"""
from __future__ import annotations

import hashlib
import json
from types import SimpleNamespace

import pytest

from src.v2 import routeur as rt

EMPREINTE_CONSIGNE_PROD = "afb0b87a4b5d"


class Doublure:
    def __init__(self, reponse: dict | str):
        self.reponse, self.recus = reponse, []
        self.chat = self

    def complete(self, **kw):
        self.recus.append(kw)
        contenu = self.reponse if isinstance(self.reponse, str) else json.dumps(self.reponse)
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=contenu))])


BASE = {"label": "in_scope", "mal_etre": "aucun", "reason": "doublure"}


@pytest.fixture(autouse=True)
def _propre(monkeypatch):
    monkeypatch.delenv("ORIENTIA_RELECTURE", raising=False)
    monkeypatch.delenv("ORIENTIA_SABOTAGE_ROUTEUR", raising=False)


def consigne_recue(etat: str | None, monkeypatch) -> str:
    if etat is not None:
        monkeypatch.setenv("ORIENTIA_RELECTURE", etat)
    d = Doublure(BASE)
    rt.RouteurV2j(client=d).classify("Quelles écoles d'ingé en Bretagne ?")
    return d.recus[0]["messages"][0]["content"]


def test_la_consigne_de_la_prod_n_a_pas_bouge():
    assert hashlib.sha256(rt.CONSIGNE_FILTRE.encode()).hexdigest()[:12] == EMPREINTE_CONSIGNE_PROD


@pytest.mark.parametrize("etat", [None, "", "off", "comptge", "COPIE"])
def test_hors_comptage_la_consigne_de_la_prod_a_l_octet(etat, monkeypatch):
    assert consigne_recue(etat, monkeypatch) == rt.CONSIGNE_FILTRE


@pytest.mark.parametrize("etat", ["comptage", "copie"])
def test_en_comptage_la_consigne_etendue(etat, monkeypatch):
    assert consigne_recue(etat, monkeypatch) == rt.CONSIGNE_FILTRE_COMPTAGE


def test_valeur_inconnue_off_avec_anomalie(monkeypatch):
    monkeypatch.setenv("ORIENTIA_RELECTURE", "on")
    e = rt.etat_relecture()
    assert e["etat"] == "off" and "inconnue" in e["anomalie"]


def test_la_consigne_etendue_garde_les_regles_de_la_prod_et_place_les_champs_apres():
    prod_sans_json = rt.CONSIGNE_FILTRE.replace(rt._JSON_PROD, "")
    assert rt.CONSIGNE_FILTRE_COMPTAGE.replace(rt._JSON_COMPTAGE, "").startswith(prod_sans_json)
    j = rt._JSON_COMPTAGE
    assert j.index('"label"') < j.index('"mal_etre"') < j.index('"reason"') < j.index('"theme"')
    for t in rt.THEMES_RELECTURE:
        assert f"`{t}`" in rt.CONSIGNE_FILTRE_COMPTAGE


def test_champs_lus_en_comptage(monkeypatch):
    monkeypatch.setenv("ORIENTIA_RELECTURE", "comptage")
    r = rt.RouteurV2j(client=Doublure({**BASE, "theme": "chances", "sante": False, "reformulation": True})).classify("x ?")
    assert (r.theme, r.sante, r.reformulation) == ("chances", False, True)


def test_champs_absents_hors_comptage():
    r = rt.RouteurV2j(client=Doublure({**BASE, "theme": "chances", "sante": False})).classify("x ?")
    assert (r.theme, r.sante, r.reformulation) == (None, None, None)


@pytest.mark.parametrize("lu, attendu", [
    ({"theme": "sante", "sante": False, "reformulation": False}, (None, False, False)),     # thème hors liste
    ({"theme": "bourses", "sante": "false", "reformulation": "oui"}, ("bourses", True, None)),  # doute : santé vraie
    ({"theme": "bourses"}, ("bourses", True, None)),                                        # santé absente : vraie
    ({}, (None, True, None)),
])
def test_lecture_stricte(lu, attendu):
    c = rt.champs_comptage(lu)
    assert (c["theme"], c["sante"], c["reformulation"]) == attendu


def test_crise_par_regex_sans_appel_ni_theme(monkeypatch):
    """E3 : la crise par regex court-circuite avant l'appel ; aucun texte ne part au modèle."""
    monkeypatch.setenv("ORIENTIA_RELECTURE", "copie")
    d = Doublure(BASE)
    r = rt.RouteurV2j(client=d).classify("je pense au suicide")
    assert r.label == "urgent" and r.via == "regex_vital" and not d.recus and r.theme is None


def test_les_decisions_de_routage_ne_changent_pas_avec_les_champs(monkeypatch):
    """Même réponse du modèle pour label et mal_etre : même routage, consigne étendue ou non."""
    rep = {"label": "in_scope", "mal_etre": "leger", "reason": "fatigue", "theme": "reorientation", "sante": False,
           "reformulation": False}
    off = rt.RouteurV2j(client=Doublure(rep)).classify("je craque en prépa, je peux aller en L2 ?")
    monkeypatch.setenv("ORIENTIA_RELECTURE", "comptage")
    on = rt.RouteurV2j(client=Doublure(rep)).classify("je craque en prépa, je peux aller en L2 ?")
    assert (off.label, off.mal_etre, off.encart, off.pre_written_response) == (on.label, on.mal_etre, on.encart, on.pre_written_response)


def test_falsification_consigne_etendue_partout(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_ROUTEUR", "consigne_etendue_partout")
    assert consigne_recue("off", monkeypatch) != rt.CONSIGNE_FILTRE
