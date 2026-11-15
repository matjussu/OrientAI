"""Lot M2, outil `ma_liste` (CONTRAT-memoire v1.4, 5.5.5 ; PLAN-MOTEUR 4 bis ; vecteurs `ma_liste`). Aucun modèle, aucune base."""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import pytest

from src.v2 import memoire as vm
from src.v2.pipeline import EtatConversation
from src.v2.profil import MaListe

RACINE = Path(__file__).resolve().parents[2]
V = json.loads((RACINE / "docs/memoire/CONTRAT-memoire-vecteurs.json").read_text(encoding="utf-8"))
LISTE = {v["id"]: v for v in V["ma_liste"]}


def jouer(v: dict) -> tuple[vm.TourMemoire, str]:
    e = v["entree"]
    etat = EtatConversation()
    etat.ids_rendus = list(e["ids_rendus"])
    tour = vm.TourMemoire(vm.depart({}, etat, date(2026, 11, 14)), "", True, liste=list(e["liste"]),
                          liste_pleine=e["liste_pleine"])
    textes = []
    for args in e["appels"]:
        textes += vm.executer_liste(MaListe.model_validate(args), tour, etat)
    return tour, " | ".join(textes)


def _verifier(v, tour, textes):
    a = v["attendu"]
    assert tour.liste_ajouts == a["ajouts"] and tour.liste_retraits == a["retraits"]
    for t in a.get("textes", []):
        assert t in textes


@pytest.mark.parametrize("vid", sorted(LISTE))
def test_vecteur_ma_liste(vid, monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_MEMOIRE", raising=False)
    _verifier(LISTE[vid], *jouer(LISTE[vid]))


@pytest.mark.parametrize("levier, rougissent", [("liste_libre", ["M-J3", "M-L2"]), ("liste_sans_garde", ["M-L6"])])
def test_leviers_rougissent(levier, rougissent, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_MEMOIRE", levier)
    for vid in rougissent:
        with pytest.raises(AssertionError):
            _verifier(LISTE[vid], *jouer(LISTE[vid]))


def test_schema_ma_liste_borne():
    with pytest.raises(Exception):
        MaListe.model_validate({"action": "ajouter", "ids": []})
    with pytest.raises(Exception):
        MaListe.model_validate({"action": "ajouter", "ids": ["a", "b", "c", "d"]})
    with pytest.raises(Exception):
        MaListe.model_validate({"action": "vider", "ids": ["psup:1"]})
