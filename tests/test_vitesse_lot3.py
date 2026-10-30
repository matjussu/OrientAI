"""Chantier vitesse, lot 3 (ordre 2026-10-30-0840) : B305, garde de temps avant la réécriture.

Garantie : s'il reste moins de `REECRITURE_MIN_S` au tour après le brouillon, la réécriture n'est pas lancée et la
réponse servie est EXACTEMENT celle que le secours d'une échéance pendant la réécriture aurait servie (même brouillon
nettoyé), seulement plus tôt. Levier de falsification : `ORIENTIA_SABOTAGE_V2=reecriture_sans_garde`.
Doublures : `tests/test_v2_lotC.py` (le lot C a posé l'échéance et le secours)."""
from __future__ import annotations

import pytest

from src.v2.pipeline import REECRITURE_MIN_S, EtatConversation
from tests.test_v2_lotC import DEPASSEMENT, _msg, _pipeline

LIRE = _msg(appels=[("lire_fiche", {"id": "psup:36433"})])
BROUILLON = "Le taux d'accès est de 6 %. Il était de 12 % avant."     # 12 % : non adossé, une réécriture est due


@pytest.fixture(autouse=True)
def propre(monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)


def _tour(avance, reponses):
    """Chaque appel au modèle fait avancer l'horloge de `avance` s ; échéance du pipeline : 120 s."""
    p, modele, _, _ = _pipeline(reponses, avance=avance)
    return p.repondre("question", EtatConversation()), modele


def test_valeur_arbitree():
    assert REECRITURE_MIN_S == 30.0          # phase0.txt §8, décision de Jarvis du 30/10


def test_garde_saute_la_reecriture_quand_il_reste_moins_de_30_s():
    r, modele = _tour(50.0, [LIRE, _msg(BROUILLON), _msg("jamais demandé")])    # 100 s écoulées, 20 s restantes
    assert len(modele.recus) == 2
    assert r["trace"]["reecriture_sautee"].startswith("échéance proche (20.0 s")
    assert r["reponse"] == "Le taux d'accès est de 6 %." and "echeance" not in r["trace"]
    assert r["trace"]["garantie_adosses"] is True


def test_meme_reponse_que_le_secours_d_une_echeance_pendant_la_reecriture():
    """Le contenu servi ne change pas : la garde rend ce que le secours rendait à 120 s."""
    garde, _ = _tour(50.0, [LIRE, _msg(BROUILLON), _msg("jamais demandé")])
    secours, modele = _tour(0.0, [LIRE, _msg(BROUILLON), DEPASSEMENT])
    assert secours["trace"]["secours"] == "brouillon" and len(modele.recus) == 3
    assert garde["reponse"] == secours["reponse"]
    assert garde["trace"]["phrases_retirees"] == secours["trace"]["phrases_retirees"] == ["Il était de 12 % avant."]


def test_temoin_avec_assez_de_temps_la_reecriture_part():
    r, modele = _tour(40.0, [LIRE, _msg(BROUILLON), _msg("Le taux d'accès est de 6 %.")])   # 40 s restantes
    assert len(modele.recus) == 3 and "reecriture_sautee" not in r["trace"]


def test_falsification_sans_garde_la_reecriture_part(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "reecriture_sans_garde")
    r, modele = _tour(50.0, [LIRE, _msg(BROUILLON), _msg("Le taux d'accès est de 6 %.")])
    assert len(modele.recus) == 3 and "reecriture_sautee" not in r["trace"]   # le 2e test rougirait


def test_sans_echeance_aucune_garde():
    p, modele, _, _ = _pipeline([LIRE, _msg(BROUILLON), _msg("Le taux d'accès est de 6 %.")], avance=50.0,
                                echeance_s=None)
    r = p.repondre("question", EtatConversation())
    assert len(modele.recus) == 3 and "reecriture_sautee" not in r["trace"]
