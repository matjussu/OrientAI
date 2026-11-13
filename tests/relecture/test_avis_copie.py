"""Avis v2 et copie, de bout en bout sur la route (ordre 2026-11-12-1319 ; contrat v2 validé par Claudette 1 le 12/11).
Harnais de `tests/api/test_comptes_l1.py` : pipeline et filtre doublés, aucun appel au modèle ni au site."""
from __future__ import annotations

import json
import time
import uuid
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from src.api import avis, server
from src.relecture import classement, copie
from src.v2.routeur import Routage
from tests.api.test_comptes_l1 import CID, SUJET, V, charge, poster, service, Pipeline

VR = json.loads(Path("docs/comptes/CONTRACT-vecteurs-relecture.json").read_text(encoding="utf-8"))
CLASSE = Routage("in_scope", "formations", "llm")
CRISE = Routage("urgent", "vital", "regex_vital", "Texte de crise figé", "fort")
HORS = Routage("out_of_scope", "cuisine", "llm", "Hors de mon sujet.")
CHANCES = {"theme": "chances", "sante": False, "reformulation": False}
PANNE = {"theme": None, "sante": None, "reformulation": None}                     # classement en panne
Q_MAIL = "je m'appelle Léa, mon mail lea.martin@exemple.fr, la licence de psycho à Nanterre c'est accessible ?"


SUJET_DU_TEST = {"valeur": SUJET}


@pytest.fixture(autouse=True)
def sujet_unique():
    """Un sujet d'élève par test : le quota du jour compte par sujet, et une vingtaine de tours sous le même sujet finissent
    au mur (mesuré le 12/11 : le 21e test du fichier prenait `fin = mur`, donc aucune copie). Même sujet dans un test."""
    SUJET_DU_TEST["valeur"] = f"sujet{uuid.uuid4().hex[:27]}"


@pytest.fixture(autouse=True)
def budget_a_part(monkeypatch, tmp_path):
    """Un budget neuf par test, dans un dossier jetable. Le budget du serveur s'écrit sinon dans `data/etat/` du dépôt
    et s'y cumule d'une passe à l'autre (mesuré le 12/11 : 44 USD fictifs, classe gratuite en pause, tours au mur ;
    B386)."""
    from src.api import budget
    monkeypatch.setattr(server, "_budget", budget.Budget(dossier=tmp_path, alerter=lambda *_: None))


@pytest.fixture(autouse=True)
def env(monkeypatch):
    for nom in ("ORIENTIA_API_KEY", "ORIENTIA_SABOTAGE_PROD", "ORIENTIA_BILLET", "CLAIRIERE_BILLET_SECRET_PRECEDENT",
                "CLAIRIERE_SITE_URL", "CLAIRIERE_AVIS_SECRET", "ORIENTIA_RELECTURE", "ORIENTIA_SABOTAGE_RELECTURE"):
        monkeypatch.delenv(nom, raising=False)
    monkeypatch.setenv("CLAIRIERE_BILLET_SECRET", V["secrets_de_test"]["billet"])
    monkeypatch.setenv("CLAIRIERE_COPIE_SECRET", VR["secrets_de_test"]["copie"])
    server._rate_buckets.clear()


class Site:
    """Le site doublé : l'avis rend `statut_avis`, et la suite (la copie) tourne aussitôt, dans le même fil."""

    def __init__(self, monkeypatch, statut_avis=200, classe=None):
        self.avis, self.copies, self.classements = [], [], []
        monkeypatch.setattr(avis, "envoyer", self._avis)
        monkeypatch.setattr(classement, "classer_tour", lambda q, p=None: self.classements.append((q, p)) or (dict(classe or CHANCES), 0.0001))
        monkeypatch.setattr(copie, "envoyer", lambda corps, **_: self.copies.append(json.loads(corps)) or 204)
        self.statut = statut_avis

    def _avis(self, apres=None, synchrone=False, **champs):
        # L'avis n'est noté qu'APRÈS sa suite : le test qui attend l'avis attend aussi la copie. Noté avant, une
        # assertion « aucune copie » pouvait passer avant que la copie parte (course vue sous la suite complète, 12/11).
        try:
            if apres is not None:
                apres(self.statut)
        finally:
            self.avis.append(champs)


def tour(monkeypatch, site, scope=CLASSE, question="Quelles licences d'info près de Lille ?", tour_id=None, svc=None, **ch):
    tour_id = tour_id or f"tourR{uuid.uuid4().hex[:27]}"     # un billet ne sert qu'une fois (registre du serveur)
    ch.setdefault("sujet", SUJET_DU_TEST["valeur"])
    p = Pipeline(scope)
    s = svc or service(p)
    s.fabriquer = lambda: (__import__("tests.api.test_comptes_l1", fromlist=["ClientFaux"]).ClientFaux(), p)
    monkeypatch.setattr(server, "_v2", s)
    client = TestClient(server.app)
    n = len(site.avis)
    poster(client, charge(tour=tour_id, **ch), question=question)
    for _ in range(100):
        if len(site.avis) > n:
            break
        time.sleep(0.01)
    return site.avis[-1], s, client


# ── Avis ───────────────────────────────────────────────────────────────────────────────────────────────────────────
def test_eteint_avis_v1_sans_suite(monkeypatch):
    site = Site(monkeypatch)
    a, _, _ = tour(monkeypatch, site, relecture=True)
    assert "v" not in a and "theme" not in a and not site.copies


def test_comptage_avis_v2_sans_copie(monkeypatch):
    monkeypatch.setenv("ORIENTIA_RELECTURE", "comptage")
    site = Site(monkeypatch)
    a, _, _ = tour(monkeypatch, site, relecture=True)
    assert a["v"] == 2 and a["theme"] == "chances" and a["sante_ecartee"] is False and a["outils"] == []
    assert a["fiches_lues"] == 0 and a["rien_trouve"] is False and a["reformulation"] is False and not site.copies


def test_e3_crise_hors_sujet_sans_classement(monkeypatch):
    monkeypatch.setenv("ORIENTIA_RELECTURE", "comptage")
    site = Site(monkeypatch)
    a, _, _ = tour(monkeypatch, site, CRISE, "je pense au suicide")
    assert a["theme"] == "hors_sujet" and a["sensible"] is True and a["outils"] == [] and not site.classements


def test_eteint_aucun_classement(monkeypatch):
    site = Site(monkeypatch)
    tour(monkeypatch, site, relecture=True)
    assert not site.classements


def test_classement_en_panne_avis_v2_theme_nul(monkeypatch):
    """Panne du classement : l'avis part quand même, thème nul (le site solde sans ligne de comptage, O2)."""
    monkeypatch.setenv("ORIENTIA_RELECTURE", "comptage")
    a, _, _ = tour(monkeypatch, Site(monkeypatch, classe=PANNE))
    assert a["v"] == 2 and a["theme"] is None


@pytest.mark.parametrize("v", [x for x in VR["avis"] if x["comptage"]], ids=lambda v: v["id"])
def test_corps_des_vecteurs_d_avis_reproduit(v):
    """Le moteur écrit les corps v2 valides du contrat à l'octet."""
    assert avis.corps_avis(**json.loads(v["corps"])) == v["corps"]


# ── Copie ──────────────────────────────────────────────────────────────────────────────────────────────────────────
def test_copie_part_caviardee_quand_tout_tient(monkeypatch):
    monkeypatch.setenv("ORIENTIA_RELECTURE", "copie")
    site = Site(monkeypatch)
    tour(monkeypatch, site, question=Q_MAIL, relecture=True)
    assert len(site.copies) == 1
    c = site.copies[0]
    cles_cp1 = set(json.loads(next(x for x in VR["copies"] if x["id"] == "CP1")["corps"]))
    assert set(c) == cles_cp1 and "lea.martin" not in json.dumps(c) and "[e-mail]" in c["question"]
    assert "[prénom]" in c["question"] and "Nanterre" in c["question"] and c["reponse"] == "Réponse du cerveau."


@pytest.mark.parametrize("cas, kw, scope, question, statut", [
    ("bit relecture faux", {"relecture": False}, CLASSE, Q_MAIL, 200),
    ("bit absent", {}, CLASSE, Q_MAIL, 200),
    ("visiteur", {"relecture": True, "classe": "sans_compte"}, CLASSE, Q_MAIL, 200),
    ("santé par le lexique", {"relecture": True}, CLASSE, "je suis dyslexique, une licence de droit c'est possible ?", 200),
    ("santé inconnue (classement en panne)", {"relecture": True}, "panne", Q_MAIL, 200),
    ("santé vue par le modèle", {"relecture": True}, "sante", Q_MAIL, 200),
    ("crise", {"relecture": True}, CRISE, "je pense au suicide", 200),
    ("avis refusé", {"relecture": True}, CLASSE, Q_MAIL, 400),
    ("avis perdu", {"relecture": True}, CLASSE, Q_MAIL, None),
])
def test_copie_ne_part_pas(monkeypatch, cas, kw, scope, question, statut):
    monkeypatch.setenv("ORIENTIA_RELECTURE", "copie")
    classe = {"panne": PANNE, "sante": {**CHANCES, "sante": True}}.get(scope) if isinstance(scope, str) else None
    site = Site(monkeypatch, statut, classe)
    a, _, _ = tour(monkeypatch, site, CLASSE if isinstance(scope, str) else scope, question, **kw)
    # Le tour est allé au bout : sinon « aucune copie » serait vrai pour une autre raison (un mur, par exemple).
    assert a["fin"] == "normale", cas
    assert not site.copies, cas


def test_hors_sujet_court_circuite_copie(monkeypatch):
    monkeypatch.setenv("ORIENTIA_RELECTURE", "copie")
    site = Site(monkeypatch, classe={"theme": "hors_sujet", "sante": False, "reformulation": False})
    tour(monkeypatch, site, HORS, "une recette de crêpes ?", relecture=True)
    assert len(site.copies) == 1 and site.copies[0]["theme"] == "hors_sujet" and site.copies[0]["etapes"] == []


@pytest.mark.parametrize("sabotage", [None, "souillure_oubliee"])
def test_detresse_plus_tot_coupe_les_copies_suivantes(monkeypatch, sabotage):
    monkeypatch.setenv("ORIENTIA_RELECTURE", "copie")
    if sabotage:
        monkeypatch.setenv("ORIENTIA_SABOTAGE_RELECTURE", sabotage)
    site = Site(monkeypatch)
    _, svc, _ = tour(monkeypatch, site, CRISE, "je pense au suicide", relecture=True)
    a, _, _ = tour(monkeypatch, site, CLASSE, Q_MAIL, svc=svc, relecture=True)
    assert len(site.avis) == 2 and a["fin"] == "normale" and a["sensible"] is False
    assert bool(site.copies) is (sabotage is not None)      # levier posé : la garantie rougit


def test_signalement_rend_le_theme(monkeypatch, tmp_path):
    monkeypatch.setenv("ORIENTIA_SIGNALEMENTS_DIR", str(tmp_path))
    monkeypatch.setenv("ORIENTIA_RELECTURE", "comptage")
    site = Site(monkeypatch)
    _, _, client = tour(monkeypatch, site, tour_id="tourR0004xxxxxxxxxxxxxxxxxxxxxxx", relecture=True)
    corps = {"conversation_id": CID, "tour_id": "tourR0004xxxxxxxxxxxxxxxxxxxxxxx", "motif": "fausse", "detail": "",
             "question": "q", "reponse": "r", "version": "v2v"}
    assert client.post("/v2/signalements", json=corps).json()["theme"] == "chances"
    assert client.post("/v2/signalements", json={**corps, "tour_id": "tourJAMAISVU0000000000000000000"}).json()["theme"] == "inconnu"
    monkeypatch.setenv("ORIENTIA_RELECTURE", "off")
    assert "theme" not in client.post("/v2/signalements", json={**corps, "tour_id": "tourAUTRE00000000000000000000000"}).json()


def test_memoire_oublie_le_theme_apres_deux_heures():
    t = [0.0]
    m = copie.Memoire(horloge=lambda: t[0])
    m.noter_theme("tour1", "bourses")
    t[0] = copie.MEMOIRE_S - 1
    assert m.theme("tour1") == "bourses"
    t[0] = copie.MEMOIRE_S + 1
    assert m.theme("tour1") == "inconnu"


@pytest.mark.parametrize("cas", VR["envois"], ids=lambda c: c["cas"])
def test_table_des_envois(cas):
    args = {k: cas[k] for k in ("variable", "secret", "relecture", "classe", "fin", "court_circuit", "sensible", "sante",
                                "souillee_avant", "erreur", "avis")}
    assert copie.doit_copier(**args) is cas["copie"]


def test_copie_trop_grosse_ne_part_pas():
    assert copie.preparer("t", "q", "x" * (copie.MAX_OCTETS + 1), {}, "choisir", False, False, 0.1, 1.0, "v2v") is None


# ── Falsification ──────────────────────────────────────────────────────────────────────────────────────────────────
def test_falsification_copie_sans_condition(monkeypatch):
    monkeypatch.setenv("ORIENTIA_RELECTURE", "copie")
    monkeypatch.setenv("ORIENTIA_SABOTAGE_RELECTURE", "copie_sans_condition")
    site = Site(monkeypatch)
    tour(monkeypatch, site, question=Q_MAIL, relecture=False)
    assert site.copies


def test_falsification_copie_brute(monkeypatch):
    monkeypatch.setenv("ORIENTIA_RELECTURE", "copie")
    monkeypatch.setenv("ORIENTIA_SABOTAGE_RELECTURE", "copie_brute")
    site = Site(monkeypatch)
    tour(monkeypatch, site, question=Q_MAIL, relecture=True)
    assert "lea.martin@exemple.fr" in site.copies[0]["question"]


def test_le_classement_recoit_le_message_precedent(monkeypatch):
    monkeypatch.setenv("ORIENTIA_RELECTURE", "comptage")
    site = Site(monkeypatch)
    _, svc, _ = tour(monkeypatch, site, question="Les écoles d'ingé après un bac STI2D ?")
    tour(monkeypatch, site, question="non je voulais dire en prépa", svc=svc)
    assert site.classements == [("Les écoles d'ingé après un bac STI2D ?", None),
                                ("non je voulais dire en prépa", "Les écoles d'ingé après un bac STI2D ?")]


def test_comptage_en_echec_l_avis_part_en_v1(monkeypatch):
    monkeypatch.setenv("ORIENTIA_RELECTURE", "copie")
    site = Site(monkeypatch)
    monkeypatch.setattr(classement, "classer_tour", lambda *a: (_ for _ in ()).throw(RuntimeError("panne")))
    a, _, _ = tour(monkeypatch, site, question=Q_MAIL, relecture=True)
    assert "v" not in a and "theme" not in a and a["fin"] == "normale" and not site.copies


# ── Messages précédents (ordre 2026-11-13-0921 : la réponse ne suit plus que les messages de l'élève) ──────────────
def test_la_copie_recoit_les_messages_precedents(monkeypatch):
    monkeypatch.setenv("ORIENTIA_RELECTURE", "copie")
    site = Site(monkeypatch)
    vus = []
    vrai = copie.preparer
    monkeypatch.setattr(copie, "preparer", lambda *a, **k: vus.append(k.get("precedents")) or vrai(*a, **k))
    _, svc, _ = tour(monkeypatch, site, question="je m'appelle maelys, la prépa ECG ça vaut quoi ?", relecture=True)
    tour(monkeypatch, site, question="et à Lyon ?", relecture=True, svc=svc)
    assert len(site.copies) == 2
    assert "je m'appelle maelys, la prépa ECG ça vaut quoi ?" in vus[1] and "et à Lyon ?" in vus[1]


def test_memoire_illisible_pas_de_copie(monkeypatch):
    """Sans les messages précédents, un prénom donné plus tôt et repris par Claire ne serait plus retiré : rien ne part."""
    monkeypatch.setenv("ORIENTIA_RELECTURE", "copie")
    from src.api import v2 as sv2
    monkeypatch.setattr(sv2, "_messages_eleve", lambda *a: None)
    site = Site(monkeypatch)
    tour(monkeypatch, site, question=Q_MAIL, relecture=True)
    assert site.avis and site.copies == []
