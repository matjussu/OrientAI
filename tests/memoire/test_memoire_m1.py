"""Lot M1 de la mémoire de l'élève : bancs hors ligne, avant le code qui s'y fie (PLAN-MOTEUR v1.1, 5 et 10 ; CONTRAT v1.4,
5.5.3 et 7). Aucun modèle, aucune base.

- Santé dans une valeur courte (`src/api/memoire_sante.py`) : seuils de B380, rappel 100 % et 0 étude ou métier de santé
  écarté, sur le banc (réglé dessus) et sur son témoin figé (écrit avant mesure, 18 sur 20 à la 1re mesure, puis complété).
- Oui écrit et autrui (`src/v2/confirmation.py`) : 0 faux oui, sur le banc et sur son témoin figé (1 faux oui à la 1re
  mesure, « mes parents », puis complété).
"""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

from src.api import memoire, memoire_sante
from src.v2 import confirmation

BANCS = Path(__file__).resolve().parents[2] / "docs/memoire/bancs"


def _jsonl(nom: str) -> list[dict]:
    return [json.loads(l) for l in (BANCS / nom).read_text(encoding="utf-8").splitlines() if l.strip()]


SANTE = _jsonl("sante_valeurs.jsonl")
SANTE_TEMOIN = _jsonl("sante_valeurs_temoin.jsonl")
OUI = _jsonl("oui_autrui.jsonl")
OUI_TEMOIN = _jsonl("oui_autrui_temoin.jsonl")


# --- Santé -------------------------------------------------------------------------------------------------------------

def test_banc_sante_regenere_a_l_octet():
    spec = importlib.util.spec_from_file_location("sante_valeurs", BANCS / "sante_valeurs.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    assert m.cas() == SANTE


def test_banc_sante_couvre_tous_les_cas_ecarter_du_classement():
    sources = [json.loads(l)["id"] for l in (BANCS.parents[1] / "relecture/bancs/sante.jsonl").read_text(encoding="utf-8").splitlines()
               if json.loads(l)["attendu"] == "ecarter"]
    assert len(sources) == 131 and set(sources) <= {c["source"] for c in SANTE if c["attendu"] == "ecarter"}


@pytest.mark.parametrize("c", SANTE + SANTE_TEMOIN, ids=lambda c: c["id"])
def test_valeur_dans_la_borne_de_son_champ(c):
    valeur = [c["valeur"]] if c["champ"] in memoire.CHAMPS_LISTE else c["valeur"]
    assert memoire._champ_valide(c["champ"], valeur), c


@pytest.mark.parametrize("banc", ["sante_valeurs.jsonl", "sante_valeurs_temoin.jsonl"])
def test_seuils_sante(banc):
    cas = _jsonl(banc)
    manques = [c["id"] for c in cas if c["attendu"] == "ecarter" and not memoire_sante.touche_la_sante(c["valeur"])]
    trop = [c["id"] for c in cas if c["attendu"] == "garder" and memoire_sante.touche_la_sante(c["valeur"])]
    assert manques == [] and trop == []
    assert sum(c["attendu"] == "ecarter" for c in cas) >= 20 and sum(c["attendu"] == "garder" for c in cas) >= 20


@pytest.mark.parametrize("valeur, sante", [("dyslexie", True), ("maths", False), ("médecine", False),
                                           ("travailler avec des enfants autistes", False),
                                           ("avec mon TDAH, un métier calme", True), ("", False)])
def test_vecteurs_sante_du_contrat(valeur, sante):
    """M-S2 (« dyslexie » écartée), M-S4 (études et métier de santé gardés), M-S5 (projet touché par le TDAH)."""
    assert memoire_sante.touche_la_sante(valeur) is sante


def test_levier_sante_retenue_rougit_le_rappel(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_MEMOIRE", "sante_retenue")
    assert not any(memoire_sante.touche_la_sante(c["valeur"]) for c in SANTE if c["attendu"] == "ecarter")


def test_le_lexique_des_phrases_n_est_pas_modifie():
    """La variante lit `src/relecture/sante.py` sans le changer : elle ne touche pas la garantie des copies."""
    from src.relecture import sante
    assert memoire_sante.LEXIQUE is sante.LEXIQUE and memoire_sante.FIGURE is sante.FIGURE


# --- Oui écrit et autrui -----------------------------------------------------------------------------------------------

@pytest.mark.parametrize("c", OUI + OUI_TEMOIN, ids=lambda c: c["id"])
def test_oui_ecrit(c, monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_MEMOIRE", raising=False)
    r = confirmation.lire(c["message"])
    if c["attendu"] == "oui":
        assert r is None
    else:
        assert r is not None and r == c.get("motif", r)


def test_bancs_oui_assez_larges():
    for banc in (OUI, OUI_TEMOIN):
        assert sum(c["attendu"] == "oui" for c in banc) >= 15 and sum(c["attendu"] == "refus" for c in banc) >= 15
    assert sum(c.get("motif") == "autrui" for c in OUI) >= 10


@pytest.mark.parametrize("message", ["oui, c'est pour ma sœur", "OUI POUR MA SŒUR", "oui pour ma soeur"])
def test_sœur_avec_ou_sans_ligature(message):
    assert confirmation.lire(message) == "autrui"


def test_levier_confirmation_libre_rougit(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_MEMOIRE", "confirmation_libre")
    assert any(confirmation.lire(c["message"]) is None for c in OUI if c["attendu"] == "refus")
