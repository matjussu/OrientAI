"""Lot vitesse 2, piste 1 (ordre 2026-10-27-0735, go de Matteo 13598, avenant 13601 ; version v2q) : `reasoning_effort`
« none » au premier appel du tour, chez Scaleway seulement.

Mesure qui fonde la piste : sonde du 26/10 chez Scaleway (`docs/vitesse/lot2/sondes/sonde_glm52.json`, BACKLOG B152),
« none » rend 0 jeton de réflexion sur glm-5.3. Chez Mistral, « none » est refusé (400, B148) : en mode mistral, la v2q
n'envoie rien. La bascule Scaleway vers Mistral garde le réglage (B153, non corrigé dans cet état de la branche, avenant
13601) : un appel « none » refusé par Scaleway tombe en panne au lieu de basculer.

Les témoins positifs (le test rougit sur la version fautive) sont joués sur une copie jetable du code, sans levier dans
le code de prod (`results/multiversion/2026-10-27_eclaireur_v2q/temoins_tests.txt`). Aucun test ne charge le .env ni
n'appelle d'API.
"""
from __future__ import annotations

import json
from types import SimpleNamespace

import pytest

from src.v2.pipeline import EtatConversation
from tests.test_v2_lotC import _msg, _pipeline

LIRE = [("lire_fiche", {"id": "psup:36433"})]


def _efforts(modele) -> list:
    return [r.get("reasoning_effort") for r in modele.recus]


def test_none_au_premier_appel_seulement():
    """Recherche, recherche, rédaction : seul le premier appel part sans réflexion."""
    p, modele, _, _ = _pipeline([_msg(appels=LIRE), _msg(appels=LIRE), _msg("Le taux d'accès est de 6 %.")],
                                effort_premier_appel="none")
    r = p.repondre("Le PASS de Lille ?", EtatConversation())
    assert _efforts(modele) == ["none", None, None]
    assert r["trace"]["effort_premier_appel"] == "none"


def test_reecriture_garde_la_reflexion():
    """Le brouillon cite 12 % (non adossé) : la réécriture est un appel de plus, sans « none »."""
    p, modele, _, _ = _pipeline([_msg(appels=LIRE), _msg("Le taux d'accès est de 6 %. Il était de 12 % avant."),
                                 _msg("Le taux d'accès est de 6 %.")], effort_premier_appel="none")
    r = p.repondre("Le PASS de Lille ?", EtatConversation())
    assert len(r["trace"]["brouillons"]) == 2                       # témoin : la réécriture a bien eu lieu
    assert _efforts(modele) == ["none", None, None]


def test_chaque_tour_repart_sans_reflexion():
    p, modele, _, _ = _pipeline([_msg(appels=LIRE), _msg("Le taux d'accès est de 6 %."),
                                 _msg(appels=LIRE), _msg("Le taux d'accès est de 6 %.")], effort_premier_appel="none")
    etat = EtatConversation()
    p.repondre("Le PASS de Lille ?", etat)
    p.repondre("Et l'an dernier ?", etat)
    assert _efforts(modele) == ["none", None, "none", None]


def test_nouvel_essai_du_premier_appel_garde_none():
    """Un premier appel en échec (hors dépassement) est rejoué par la boucle des essais : c'est toujours le premier."""
    p, modele, _, sommeils = _pipeline([RuntimeError("HTTP 500"), _msg(appels=LIRE), _msg("Le taux d'accès est de 6 %.")],
                                       effort_premier_appel="none")
    p.repondre("Le PASS de Lille ?", EtatConversation())
    assert sommeils == [5] and _efforts(modele) == ["none", "none", None]


def test_sans_le_parametre_rien_ne_change():
    """La v2p : aucun `reasoning_effort` envoyé, et la trace ne porte pas la clé (format d'avant)."""
    p, modele, _, _ = _pipeline([_msg(appels=LIRE), _msg("Le taux d'accès est de 6 %.")])
    r = p.repondre("Le PASS de Lille ?", EtatConversation())
    assert _efforts(modele) == [None, None] and "effort_premier_appel" not in r["trace"]
    assert all("reasoning_effort" not in x for x in modele.recus)


def test_reglage_general_garde_hors_premier_appel():
    p, modele, _, _ = _pipeline([_msg(appels=LIRE), _msg("Le taux d'accès est de 6 %.")],
                                effort_premier_appel="none", reasoning_effort="low")
    p.repondre("Le PASS de Lille ?", EtatConversation())
    assert _efforts(modele) == ["none", "low"]


# ── Fabrique : la v2q n'envoie « none » que chez Scaleway ─────────────────────────────────
class _OutilsLot:
    conversation = fil = metiers_actif = metiers_v06 = lot_v2 = True


@pytest.fixture
def _cles(monkeypatch):
    monkeypatch.setenv("MISTRAL_API_KEY", "test")
    monkeypatch.setenv("SCALEWAY_API_KEY", "test")


SCALEWAY = {"demande": "scaleway", "actif": "scaleway", "anomalie": None}
MISTRAL = {"demande": "mistral", "actif": "mistral", "anomalie": None}


def test_fabrique_v2q_scaleway_pose_none(monkeypatch, _cles):
    from src.api import v2 as sv2
    monkeypatch.setattr(sv2, "VERSION", "v2q")
    p = sv2.fabrique_mistral(_OutilsLot(), SCALEWAY)()[1]
    assert p.effort_premier_appel == "none" and p.reasoning_effort is None and p.modele == "glm-5.3"


def test_fabrique_v2q_mistral_n_envoie_rien(monkeypatch, _cles):
    """Mistral refuse « none » (400, B148) : servie par Mistral, la v2q se comporte comme la v2p."""
    from src.api import v2 as sv2
    monkeypatch.setattr(sv2, "VERSION", "v2q")
    p = sv2.fabrique_mistral(_OutilsLot(), MISTRAL)()[1]
    assert p.effort_premier_appel is None and p.reasoning_effort is None


def test_fabrique_v2q_scaleway_tombee_sur_mistral_n_envoie_rien(monkeypatch, _cles):
    """Clé Scaleway absente : `choix()` sert Mistral (anomalie dite), donc pas de « none »."""
    from src.api import cerveau
    from src.api import v2 as sv2
    monkeypatch.setattr(sv2, "VERSION", "v2q")
    monkeypatch.setenv("ORIENTIA_CERVEAU", "scaleway")
    monkeypatch.delenv("SCALEWAY_API_KEY")
    c = cerveau.choix()
    assert c["actif"] == "mistral" and c["anomalie"]
    assert sv2.fabrique_mistral(_OutilsLot(), c)()[1].effort_premier_appel is None


def test_fabrique_v2p_scaleway_n_envoie_rien(monkeypatch, _cles):
    from src.api import v2 as sv2
    monkeypatch.setattr(sv2, "VERSION", "v2p")
    assert sv2.fabrique_mistral(_OutilsLot(), SCALEWAY)()[1].effort_premier_appel is None


def test_v2q_est_la_v2p_plus_un_parametre(monkeypatch, _cles):
    """Une seule variable contre la prod : mêmes réglages de pipeline que la v2p, à `effort_premier_appel` près."""
    from src.api import v2 as sv2
    reglages = {}
    for v in ("v2p", "v2q"):
        monkeypatch.setattr(sv2, "VERSION", v)
        p = sv2.fabrique_mistral(_OutilsLot(), SCALEWAY)()[1]
        reglages[v] = {k: x for k, x in vars(p).items()
                       if k not in ("client", "outils", "classifieur", "sommeil", "horloge", "date_du_jour",
                                    "effort_premier_appel")}
        reglages[v]["date"] = p.date_du_jour is not None
    assert reglages["v2p"] == reglages["v2q"]
    assert sv2.PROMPTS["v2q"] == sv2.PROMPTS["v2p"]
    assert json.dumps(reglages["v2q"]["catalogue"]) == json.dumps(reglages["v2p"]["catalogue"])


def test_le_sdk_scaleway_recoit_none_puis_rien():
    """Bout à bout par le client du cerveau (`ClientCerveau`) : le SDK de Scaleway reçoit « none » au premier appel du
    tour, puis rien ; Mistral ne reçoit aucun appel du cerveau."""
    from src.api import cerveau
    from src.v2.pipeline import Pipeline
    from tests.api.test_cerveau import SdkFaux, reponse
    from tests.test_v2 import FiltreFaux, OutilsFaux
    appel_outil = _msg(appels=LIRE)
    appel_outil.model = cerveau.MODELE_SCALEWAY
    appel_outil.usage = SimpleNamespace(prompt_tokens=100, completion_tokens=20)
    scaleway, mistral = SdkFaux(appel_outil, reponse(cerveau.MODELE_SCALEWAY, "Bonjour.")), SdkFaux()
    client = cerveau.ClientCerveau(mistral, scaleway)
    p = Pipeline(client, outils=OutilsFaux(), classifieur=FiltreFaux(), sommeil=lambda s: None,
                 modele=cerveau.MODELE_SCALEWAY, effort_premier_appel="none")
    p.repondre("question", EtatConversation())
    assert [k.get("reasoning_effort") for k in scaleway.recus] == ["none", None] and mistral.recus == []
