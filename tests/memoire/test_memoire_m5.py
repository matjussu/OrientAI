"""Lot M5, relance R1 (RELANCES-partie-moteur, Matteo 15376 ; B408) : l'échéance proche reçue du site entre dans le bloc de
la consigne tant que Claire ne l'a pas dite, une fois par conversation. Texte de la ligne validé par Matteo (15410).
Aucun modèle, aucune base."""
from __future__ import annotations

from datetime import date

import pytest

from src.v2 import memoire as vm
from src.v2 import prompt
from src.v2.pipeline import EtatConversation
from tests.memoire.test_memoire_m2_catalogue import _pipeline

VOEUX = {"id": "parcoursup-voeux-fin-2027", "date": "2027-03-11", "libelle": "Dernier jour pour formuler vos vœux sur Parcoursup",
         "source": "calendrier officiel Parcoursup 2027"}
CONFIRMATION = {"id": "parcoursup-confirmation-fin-2027", "date": "2027-04-01",
                "libelle": "Dernier jour pour confirmer vos vœux", "source": "calendrier officiel Parcoursup 2027"}


def _consigne(p, etat) -> str:
    return prompt.systeme(etat.profil.pour_le_modele(), "v11", "P", memoire=p._contexte_memoire(etat))


@pytest.mark.parametrize("iso, attendu", [("2027-03-11", "jeudi 11 mars 2027"), ("2027-04-01", "jeudi 1er avril 2027"),
                                          ("2026-12-17", "jeudi 17 décembre 2026")])
def test_jour_en_lettres(iso, attendu):
    assert vm.jour_en_lettres(iso) == attendu


def test_echeance_dans_la_consigne_tant_qu_elle_n_est_pas_dite():
    p, etat = _pipeline(), EtatConversation()
    p._ouvrir_memoire("quelles licences ?", etat, {"allumee": True, "echeances": [VOEUX]})
    c = _consigne(p, etat)
    assert ("Échéance proche pour cet élève : Dernier jour pour formuler vos vœux sur Parcoursup, le jeudi 11 mars 2027 "
            "(calendrier officiel Parcoursup 2027).") in c
    vm.finir_tour(etat.tour_memoire, etat, "tour1AAAAAAAAAA", "Je regarde les licences de Lyon.")      # pas dite
    p._ouvrir_memoire("et les BUT ?", etat, {"allumee": True, "echeances": [VOEUX]})
    assert "Échéance proche" in _consigne(p, etat)
    vm.finir_tour(etat.tour_memoire, etat, "tour2AAAAAAAAAA", "Attention, les vœux ferment le jeudi 11 mars.")   # dite
    p._ouvrir_memoire("et les prépas ?", etat, {"allumee": True, "echeances": [VOEUX]})
    assert "Échéance proche" not in _consigne(p, etat)                    # une fois par conversation


def test_le_1er_se_lit_avec_ou_sans_er():
    for reponse in ("Confirme avant le 1er avril.", "Confirme avant le 1 avril."):
        etat = EtatConversation()
        t = vm.TourMemoire(vm.depart({}, etat, date(2027, 3, 20)), "q", True, echeances=[CONFIRMATION])
        vm.finir_tour(t, etat, "tour1AAAAAAAAAA", reponse)
        assert etat.echeances_dites == [CONFIRMATION["id"]]


def test_sans_echeance_aucune_ligne():
    p, etat = _pipeline(), EtatConversation()
    p._ouvrir_memoire("quelles licences ?", etat, {"allumee": True})
    assert "Échéance proche" not in _consigne(p, etat)


def test_texte_de_l_echeance_est_le_texte_valide():
    """Validé tel quel par Matteo (15410), lu dans memoire_textes.json (recopié par script depuis PLAN-MOTEUR 3.1 ter)."""
    assert vm.ECHEANCE is vm.TEXTES["echeance"]
    assert vm.ECHEANCE.startswith("Échéance proche pour cet élève : {libelle}, le {jour} ({source}).")
    # Phrase ajoutée par Matteo (15426, 15/11) après le jeu réel, où l'échéance était redite dans la réponse (C4.1) :
    assert vm.ECHEANCE.endswith("sinon, n'en parle pas. Si ta réponse donne déjà cette date, ne la répète pas.")
