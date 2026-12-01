"""Lot M3, usage `memoire` de `/v2/court` (CONTRAT-memoire v1.5, section 6 ; PLAN-MOTEUR 6) : consigne du moteur,
questions de l'élève et noms des formations seulement, contrôles de sortie, 409 au second appel. Le modèle est une
doublure ; aucun réseau."""
from __future__ import annotations

import json
from pathlib import Path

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


# Le résumé de C1 rendu par le modèle au jeu réel du scénario (go 15421), lu dans sa trace : « Il cherchait... ».
TRACE_REELLE = Path(__file__).resolve().parents[2] / "results/memoire/2026-11-14_scenario_reel/trace.json"
(C1_REEL,) = [r["texte"] for r in json.loads(TRACE_REELLE.read_text(encoding="utf-8"))["resumes"] if r["date"] == "2027-02-10"]


def test_consigne_du_resume_dit_l_utilisateur_jamais_il_ni_elle():
    """Matteo 15426 : « l'utilisateur » seulement, le prénom n'étant jamais envoyé au moteur (CONTRAT v1.7, 3.1)."""
    assert "Écris « l'utilisateur », jamais « il » ni « elle »." in TEXTES["resume"]
    assert "prénom" not in TEXTES["resume"]


def test_la_consigne_du_resume_ne_dit_plus_il_elle_meme():
    """Jarvis, délégation de nuit (15/11), règle de Matteo 15426 appliquée à la consigne elle-même : hors de la phrase qui
    l'interdit, aucun « il » ni « elle » isolé."""
    import re
    reste = TEXTES["resume"].replace("Écris « l'utilisateur », jamais « il » ni « elle ».", "")
    assert reste != TEXTES["resume"]
    assert not re.search(r"\b(?:il|elle)s?\b", reste, flags=re.I), re.findall(r".{20}\b(?:il|elle)s?\b.{20}", reste, flags=re.I)
    assert "à l'imparfait, sans tutoyer : ses recherches, ce qui l'intéressait, ses hésitations." in TEXTES["resume"]
    # B418 (consigne v12, ordre 2026-11-30-1950 ; texte validé par Matteo, 15506) : la préférence et le goût s'ajoutent.
    assert "aucune formation, aucune préférence ni aucun goût que l'utilisateur n'a pas dits lui-même." in TEXTES["resume"]


@pytest.mark.parametrize("sortie", [C1_REEL, "Elle cherchait un BUT.", "L'utilisateur cherchait un BUT. Il hésitait.",
                                    "L'utilisateur visait Lyon ! Ils déménageaient.", "Elles cherchaient un BTS."])
def test_une_phrase_qui_commence_par_il_ou_elle_texte_null(sortie, modele):
    assert C1_REEL.startswith("Il cherchait")
    modele.sortie = sortie
    r = _post({"usage": "memoire", "messages_eleve": MSGS})
    assert r.status_code == 200 and r.json()["texte"] is None           # le site retombe sur sa ligne simple (6)


@pytest.mark.parametrize("sortie", ["L'utilisateur cherchait un BUT ; il hésitait avec un BTS.",
                                    "L'utilisateur visait une île. Ilona n'est pas un pronom."])
def test_il_hors_debut_de_phrase_passe(sortie, modele):
    modele.sortie = sortie
    assert _post({"usage": "memoire", "messages_eleve": MSGS}).json()["texte"] == sortie


def test_levier_resume_libre_laisse_passer_il(modele, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_MEMOIRE", "resume_libre")
    modele.sortie = C1_REEL
    assert _post({"usage": "memoire", "messages_eleve": MSGS}).json()["texte"] == C1_REEL
