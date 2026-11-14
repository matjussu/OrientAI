"""Lot M3, usage `memoire` de `/v2/court` (CONTRAT-memoire v1.5, section 6 ; PLAN-MOTEUR 6) : consigne du moteur,
questions de l'élève et noms des formations seulement, contrôles de sortie, 409 au second appel. Le modèle est une
doublure ; aucun réseau."""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from src.api import court, server
from src.v2.memoire import TEXTES
from tests.api.conftest import _etat_comptes_isole  # noqa: F401
from tests.api.test_comptes_l1 import charge, env  # noqa: F401
from src.api import billet


@pytest.fixture
def modele(monkeypatch):
    appels = []

    def faux(systeme, texte, max_tokens):
        appels.append({"systeme": systeme, "texte": texte})
        return faux.sortie, 0.0001
    faux.sortie = "Cherchait un BUT informatique près de Lyon."
    monkeypatch.setattr(court, "appeler", faux)
    monkeypatch.setattr(server, "_resumes_memoire", court.ResumesMemoire())    # un registre neuf par test
    monkeypatch.setenv("ORIENTIA_MEMOIRE", "on")
    monkeypatch.setenv("ORIENTIA_RELECTURE", "comptage")
    monkeypatch.delenv("ORIENTIA_SABOTAGE_MEMOIRE", raising=False)
    faux.appels = appels
    return faux


def _post(corps, ch=None):
    return TestClient(server.app).post("/v2/court", json=corps, headers={"x-clairiere-billet": billet.signer(ch or charge())})


MSGS = ["Je cherche un BUT informatique près de Lyon", "et un BTS SIO ?"]


def test_consigne_du_moteur_et_entree_sans_reponses_de_claire(modele):
    r = _post({"usage": "memoire", "messages_eleve": MSGS, "formations": ["BUT informatique, IUT Lyon 1"]})
    assert r.status_code == 200 and r.json()["texte"] == "Cherchait un BUT informatique près de Lyon."
    (a,) = modele.appels
    assert a["systeme"] == TEXTES["resume"]                       # consigne validée (15372), jamais celle du site
    assert all(m in a["texte"] for m in MSGS) and "BUT informatique, IUT Lyon 1" in a["texte"]


def test_un_resume_par_tour_409_au_second(modele):
    ch = charge(tour="tourRAAAAAAAAAAAAAAAAAAAAAAAAAAA")
    assert _post({"usage": "memoire", "messages_eleve": MSGS}, ch).status_code == 200
    r = _post({"usage": "memoire", "messages_eleve": MSGS}, ch)
    assert r.status_code == 409 and r.json()["code"] == "BILLET_DEJA_UTILISE" and len(modele.appels) == 1


@pytest.mark.parametrize("sortie", ["RIEN", "", "x" * 241, "Cherchait une licence avec 85 % de réussite.",
                                    "Hésitait à cause de sa dyslexie."])
def test_controles_de_sortie_texte_null(sortie, modele):
    modele.sortie = sortie
    r = _post({"usage": "memoire", "messages_eleve": MSGS})
    assert r.status_code == 200 and r.json()["texte"] is None


def test_un_chiffre_de_l_eleve_passe(modele):
    modele.sortie = "Visait une formation à moins de 50 km de Lyon."
    r = _post({"usage": "memoire", "messages_eleve": ["une formation à moins de 50 km de Lyon"]})
    assert r.json()["texte"] == "Visait une formation à moins de 50 km de Lyon."


def test_m_s6_entree_qui_touche_la_sante_texte_null_sans_appel(modele):
    r = _post({"usage": "memoire", "messages_eleve": ["je suis dyslexique, quelle licence ?"]})
    assert r.status_code == 200 and r.json()["texte"] is None and modele.appels == []


def test_levier_resume_libre_rougit_m_s6(modele, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_MEMOIRE", "resume_libre")
    modele.sortie = "Hésitait à cause de sa dyslexie."
    r = _post({"usage": "memoire", "messages_eleve": ["je suis dyslexique, quelle licence ?"]})
    assert r.json()["texte"] is not None


@pytest.mark.parametrize("corps", [{"usage": "memoire", "messages_eleve": ["x" * 501]},
                                   {"usage": "memoire", "messages_eleve": ["q"] * 21},
                                   {"usage": "memoire", "messages_eleve": MSGS, "formations": ["f" * 121]},
                                   {"usage": "memoire", "messages_eleve": []}])
def test_bornes_de_la_requete(corps, modele):
    assert _post(corps).status_code == 422 and modele.appels == []


def test_memoire_coupee_ou_sans_compte_refuse(modele, monkeypatch):
    assert _post({"usage": "memoire", "messages_eleve": MSGS}, charge(classe="sans_compte")).status_code == 403
    monkeypatch.setenv("ORIENTIA_MEMOIRE", "off")
    assert _post({"usage": "memoire", "messages_eleve": MSGS}).status_code == 403
    assert modele.appels == []


def test_titre_et_resume_du_site_inchanges(modele):
    """Les deux usages d'avant gardent leur forme : consigne fournie par le site, `texte` requis."""
    assert _post({"usage": "titre", "systeme": "s", "texte": "t"}).status_code in (200, 403)
    assert _post({"usage": "resume", "texte": "t"}).status_code == 422
