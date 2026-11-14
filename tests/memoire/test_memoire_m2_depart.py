"""Lot M2, profil de départ (CONTRAT-memoire v1.4, 4.1 à 4.4 ; vecteurs `depart` du fichier partagé). Aucun modèle, aucune base."""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import pytest

from src.v2 import memoire as vm
from src.v2.pipeline import EtatConversation
from src.v2.profil import Profil

RACINE = Path(__file__).resolve().parents[2]
V = json.loads((RACINE / "docs/memoire/CONTRAT-memoire-vecteurs.json").read_text(encoding="utf-8"))
DEPART = {v["id"]: v for v in V["depart"]}


def _etat(e: dict | None) -> EtatConversation:
    etat = EtatConversation()
    if e is not None:
        etat.profil = Profil(**e["profil"])
        etat.dernier_tour = e["dernier_tour"]
        etat.propositions = list(e["propositions"])
        etat.sources = dict(e["sources"])
    return etat


def _plat(profil: Profil) -> dict:
    return {k: v for k, v in profil.pour_le_modele().items() if k not in ("code_insee", "formations_citees")}


@pytest.mark.parametrize("vid", sorted(DEPART))
def test_vecteur_depart(vid):
    v = DEPART[vid]
    e = v["entree"]
    d = vm.depart(e["memoire"], _etat(e["etat"]), date.fromisoformat(e["aujourd_hui"]))
    a = v["attendu"]
    assert d.regle == a["depart"]
    assert _plat(d.profil) == a["profil_depart"]
    assert {k: s for k, s in d.sources.items() if k in a["profil_depart"]} == a["sources"]
    if "en_attente" in a:
        assert d.en_attente == a["en_attente"]


def test_regle_2_garde_les_formations_citees_de_l_etat():
    """4.1, règle 2 : la reprise ne porte que 27 formations citées ; l'état garde les siennes, entières."""
    etat = _etat({"profil": {"commune": "Lyon", "code_insee": "69123"}, "dernier_tour": "tourNAAAAAAAA", "propositions": [],
                  "sources": {}})
    etat.profil.citer([f"psup:{i}" for i in range(30)])
    m = {"v": 1, "allumee": True, "reprise": {"le": "2026-11-14T10:00:00Z", "tour_id": "tourNAAAAAAAA",
                                             "profil": {"commune": "Bordeaux", "formations_citees": ["psup:1"]}, "propositions": []}}
    d = vm.depart(m, etat, date(2026, 11, 14))
    assert d.regle == "reprise" and len(d.profil.formations_citees) == 30 and d.profil.commune == "Bordeaux"


def test_levier_depart_toujours_reprise_rougit_m_c3(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_MEMOIRE", "depart_toujours_reprise")
    e = DEPART["M-C3"]["entree"]
    d = vm.depart(e["memoire"], _etat(e["etat"]), date.fromisoformat(e["aujourd_hui"]))
    assert d.regle != DEPART["M-C3"]["attendu"]["depart"]


def test_levier_reponses_ignorees_rougit_m_pr21(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_MEMOIRE", "reponses_ignorees")
    e = DEPART["M-PR21"]["entree"]
    d = vm.depart(e["memoire"], _etat(e["etat"]), date.fromisoformat(e["aujourd_hui"]))
    assert d.en_attente != DEPART["M-PR21"]["attendu"]["en_attente"]


@pytest.mark.parametrize("jour, attendu", [(date(2026, 11, 14), date(2026, 9, 1)), (date(2027, 3, 2), date(2026, 9, 1)),
                                           (date(2026, 9, 1), date(2026, 9, 1)), (date(2026, 8, 31), date(2025, 9, 1))])
def test_debut_d_annee_scolaire(jour, attendu):
    assert vm.debut_annee(jour) == attendu
