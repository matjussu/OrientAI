"""Lot M2, proposition et oui écrit (CONTRAT-memoire v1.4, 5.5 ; vecteurs `propositions`, 8.7). La doublure du modèle fixe
les appels d'outil ; le résolveur des communes est celui des vecteurs. Aucun modèle, aucune base."""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import pytest

from src.v2 import memoire as vm
from src.v2.pipeline import EtatConversation
from src.v2.profil import MettreAJourMemoire, Profil

RACINE = Path(__file__).resolve().parents[2]
V = json.loads((RACINE / "docs/memoire/CONTRAT-memoire-vecteurs.json").read_text(encoding="utf-8"))
PROPS = {v["id"]: v for v in V["propositions"]}
JOUR = date(2026, 11, 14)


def jouer(v: dict) -> list[dict]:
    """Rejoue les tours du vecteur ; rend, par tour, ce que le code a écrit."""
    etat = EtatConversation()
    etat.profil = Profil(**v["depart"]["profil"])
    etat.sources = dict(v["depart"]["sources"])
    etat.dernier_tour = "tour0AAAAAAAAA"          # état vivant : la règle 3 porte le profil du vecteur
    sorties = []
    for i, t in enumerate(v["tours"], start=1):
        memoire = {}
        if "reponses" in t:
            memoire["reponses"] = {"tour_id": etat.dernier_tour, "items": t["reponses"]["items"]}
        tour = vm.TourMemoire(vm.depart(memoire, etat, JOUR), t["message"], t["avis_precedent"] == "sur")
        textes = []
        for args in t["appels"]:
            p = MettreAJourMemoire.model_validate(args)
            code = v["communes"].get(vm.norme(p.commune)) if p.commune else None
            textes += vm.executer_profil(p, tour, etat, code)
        sorties.append({"changements": tour.liste_changements(), "propositions": tour.propositions, "journal": tour.journal,
                        "profil": etat.profil.pour_le_modele(), "textes": " | ".join(textes)})
        vm.finir_tour(tour, etat, f"tour{i}AAAAAAAAA")
    return sorties


def _verifier(v: dict, sorties: list[dict]) -> None:
    for t, s in zip(v["tours"], sorties):
        a = t["attendu"]
        assert s["changements"] == a["changements"]
        assert s["propositions"] == a["propositions"]
        assert s["journal"] == a["journal"]
        for champ, valeur in (a.get("profil") or {}).items():
            assert s["profil"].get(champ) == valeur, champ
        for texte in a.get("textes", []):
            assert texte in s["textes"]


@pytest.mark.parametrize("vid", sorted(PROPS))
def test_vecteur_proposition(vid, monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_MEMOIRE", raising=False)
    _verifier(PROPS[vid], jouer(PROPS[vid]))


@pytest.mark.parametrize("levier, rougissent", [
    ("proposition_ignoree", ["M-PR1", "M-PR4", "M-PR8"]),
    ("confirmation_libre", ["M-PR6", "M-PR7", "M-PR9", "M-PR10", "M-PR12"]),
    ("liste_remplace", ["M-PR20"]),
])
def test_leviers_rougissent(levier, rougissent, monkeypatch):
    """PLAN-MOTEUR 7 et CONTRAT 8.7 : chaque levier fait rougir ses vecteurs."""
    monkeypatch.setenv("ORIENTIA_SABOTAGE_MEMOIRE", levier)
    for vid in rougissent:
        with pytest.raises(AssertionError):
            _verifier(PROPS[vid], jouer(PROPS[vid]))


def test_texte_de_proposition_valide_a_l_octet():
    """Le texte rendu au modèle est celui validé par Matteo (15389), recopié par script depuis PLAN-MOTEUR 3.1."""
    assert vm.TEXTES["proposition"].startswith("Pas enregistré : il faut l'accord de l'élève. Ce que tu savais : {avant}.")
    assert len(vm.TEXTES["bloc"]) == 3 and len(vm.TEXTES["v11"]) == 3


def test_schema_de_la_v2w_dit_jamais_la_sante():
    s = json.dumps(MettreAJourMemoire.model_json_schema(), ensure_ascii=False)
    assert "jamais la santé de l'élève ou d'un proche" in s and "oublier" in s and "projet" in s
