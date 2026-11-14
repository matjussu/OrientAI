"""Lot M3 de la mémoire de l'élève (CONTRAT-memoire v1.5, 3, 5.1 à 5.3, 7) : la route lit `memoire`, le cerveau la reçoit
filtrée, `done.memoire` porte les marques d'affichage, l'envoi signé part après l'avis 200. Doublure du modèle ; aucune
base, aucun réseau (l'envoi est capturé)."""
from __future__ import annotations

import json
from datetime import date

import pytest
from fastapi.testclient import TestClient

from src.api import memoire as mem
from src.api import server
from src.api import v2 as sv2
from src.v2 import memoire as vm
from src.v2.pipeline import EtatConversation
from src.v2.profil import MettreAJourMemoire, Profil
from tests.api.conftest import _etat_comptes_isole  # noqa: F401  (budget, tours et résumés isolés par test)
from tests.api.test_comptes_l1 import CID, FORT, NORMAL, Pipeline, charge, env, poster, service, trames  # noqa: F401

LYON = {"le": "2026-11-14T10:00:00Z", "tour_id": "tourNAAAAAAAAAAA", "profil": {"commune": "Lyon", "code_insee": "69123"},
        "propositions": []}


class PipelineMemoire(Pipeline):
    """Ouvre la mémoire du tour comme le vrai pipeline, puis joue les appels d'outil fixés par le test."""
    memoire = True

    def __init__(self, scope, appels=(), codes=None):
        super().__init__(scope)
        self.appels, self.codes, self.recue = list(appels), codes or {}, None

    def repondre(self, message, etat, on_etape=None, memoire=None):
        self.recue = memoire
        tour = vm.TourMemoire(vm.depart(memoire or {}, etat, date(2026, 11, 14)), message, etat.dernier_tour in etat.avis_surs,
                              liste=list((memoire or {}).get("liste") or []))
        etat.profil, etat.tour_memoire = tour.depart.profil, tour
        r = super().repondre(message, etat, on_etape)
        if r["trace"]["filtre"].get("mal_etre") in ("leger", "fort"):
            tour.sensible = True
        for args in self.appels:
            p = MettreAJourMemoire.model_validate(args)
            vm.executer_profil(p, tour, etat, self.codes.get(p.commune))
        return r


@pytest.fixture(autouse=True)
def _controle_qui_laisse_passer(monkeypatch):
    """Le contrôle santé par le modèle (v1.6) est testé à part (test_memoire_v16_controle.py) : ici, une doublure qui ne
    refuse rien, pour que ces tests gardent leur objet. Aucun appel réseau dans tous les cas."""
    from src.api import court
    monkeypatch.setattr(court, "appeler", lambda consigne, texte, mt: (
        __import__("json").dumps({"sante": [False] * len(__import__("json").loads(texte)["valeurs"])}), 0.0))


@pytest.fixture
def allumee(monkeypatch):
    monkeypatch.setenv("ORIENTIA_MEMOIRE", "on")
    monkeypatch.setenv("ORIENTIA_RELECTURE", "comptage")
    for nom in ("ORIENTIA_SABOTAGE_MEMOIRE", "ORIENTIA_SABOTAGE_V2"):
        monkeypatch.delenv(nom, raising=False)


def _monter(monkeypatch, p):
    monkeypatch.setattr(server, "_v2", service(p))
    return TestClient(server.app)


def _done(r) -> dict:
    return [t for t in trames(r.text) if t["type"] == "done"][0]


# --- La route --------------------------------------------------------------------------------------------------------

def test_m_f0_interrupteur_coupe_aucune_cle_memoire(monkeypatch):
    monkeypatch.delenv("ORIENTIA_MEMOIRE", raising=False)
    p = PipelineMemoire(NORMAL)
    d = _done(poster(_monter(monkeypatch, p), charge(), memoire={"v": 1, "allumee": True, "reprise": LYON}))
    assert "memoire" not in d and p.recue == {}


def test_m_f1_memoire_absente(monkeypatch, allumee):
    d = _done(poster(_monter(monkeypatch, PipelineMemoire(NORMAL)), charge()))
    assert d["memoire"]["lue"] is False and d["memoire"]["blocs_ecartes"] == [{"bloc": "memoire", "motif": "absente"}]


def test_m_pr1_par_la_route_proposition_dans_done(monkeypatch, allumee):
    p = PipelineMemoire(NORMAL, appels=[{"commune": "Bordeaux"}], codes={"Bordeaux": "33063"})
    d = _done(poster(_monter(monkeypatch, p), charge(), memoire={"v": 1, "allumee": True, "reprise": LYON}))
    assert d["memoire"]["a_change"] is False
    assert d["memoire"]["propositions"] == [{"n": 1, "champ": "commune", "type": "modif", "valeur": "Bordeaux",
                                             "lies": {"code_insee": "33063"}, "avant": "Lyon"}]


def test_m_pr11_tour_sensible_aucune_proposition(monkeypatch, allumee):
    p = PipelineMemoire(FORT, appels=[{"commune": "Bordeaux"}], codes={"Bordeaux": "33063"})
    d = _done(poster(_monter(monkeypatch, p), charge(), memoire={"v": 1, "allumee": True, "reprise": LYON}))
    assert d["memoire"]["propositions"] == [] and d["memoire"]["a_change"] is False


def test_m_f7_sans_compte_rien_recu_par_le_cerveau(monkeypatch, allumee):
    p = PipelineMemoire(NORMAL)
    d = _done(poster(_monter(monkeypatch, p), charge(classe="sans_compte"), memoire={"v": 1, "allumee": True, "reprise": LYON}))
    assert p.recue == {"allumee": False} and d["memoire"]["blocs_ecartes"] == [{"bloc": "memoire", "motif": "sans_compte"}]


def test_m_s5_valeur_de_sante_recue_ecartee_avant_la_consigne(allumee):
    lecture = mem.lire({"v": 1, "allumee": True, "profil": {
        "projet": {"valeur": "avec mon TDAH, un métier calme", "maj_le": "2026-11-12"},
        "interets": [{"valeur": "maths", "maj_le": "2026-11-12"}, {"valeur": "dyslexie", "maj_le": "2026-11-12"}]}},
        classe="gratuit", avec_billet=True)
    m = mem.pour_le_cerveau(lecture)
    assert "projet" not in m["profil"] and [e["valeur"] for e in m["profil"]["interets"]] == ["maths"]


# --- Après l'avis : avis sûr et envoi --------------------------------------------------------------------------------

def _tour_servi(appels, profil=None, codes=None, sensible=False, citees=0):
    etat = EtatConversation(profil=Profil(**(profil or {})))
    etat.dernier_tour = "tour0AAAAAAAAAAA"
    etat.profil.citer([f"psup:{i}" for i in range(citees)])
    t = vm.TourMemoire(vm.depart({}, etat, date(2026, 11, 14)), "question", True)
    t.sensible = sensible
    for args in appels:
        p = MettreAJourMemoire.model_validate(args)
        vm.executer_profil(p, t, etat, (codes or {}).get(p.commune))
    lecture = mem.lire({"v": 1, "allumee": True}, classe="gratuit", avec_billet=True)
    contexte = sv2.ContexteTour(reservation=None, budget=None, tour_id="tourXAAAAAAAAAAA", avec_billet=True, classe="gratuit",
                                memoire=lecture, le="2026-11-14T15:02:11Z")
    return sv2.Tour(tache=None, file=None, t0=0.0, contexte=contexte, etat=etat, tour_memoire=t)


@pytest.fixture
def envois(monkeypatch):
    partis = []
    monkeypatch.setattr(mem, "envoyer", lambda corps: partis.append(json.loads(corps)) or 204)
    return partis


def test_envoi_apres_avis_200_forme_de_5_2(allumee, envois):
    tour = _tour_servi([{"projet": "développeur"}])
    sv2._memoire_apres_avis(tour, 200, sensible=False, sante=False)
    (corps,) = envois
    assert set(corps) == {"v", "tour_id", "le", "depart", "profil", "changements", "propositions", "ecartes", "liste"}
    assert corps["tour_id"] == "tourXAAAAAAAAAAA" and corps["le"] == "2026-11-14T15:02:11Z" and corps["depart"] == "etat"
    assert corps["changements"] == [{"champ": "projet", "type": "ajout", "valeur": "développeur", "avant": None,
                                     "avant_de": None, "confirme": None}]
    assert tour.etat.avis_surs == ["tourXAAAAAAAAAAA"]                     # condition 4 du oui écrit au tour suivant


def test_m_s2_valeur_de_sante_retiree_de_l_envoi(allumee, envois):
    tour = _tour_servi([{"interets": ["dyslexie", "maths"]}])
    sv2._memoire_apres_avis(tour, 200, sensible=False, sante=False)
    (corps,) = envois
    assert corps["profil"]["interets"] == ["maths"] and corps["ecartes"] == ["interets"]
    assert [c["valeur"] for c in corps["changements"]] == ["maths"]


def test_m_f11_formations_citees_coupees_a_27(allumee, envois):
    tour = _tour_servi([], citees=28)
    sv2._memoire_apres_avis(tour, 200, sensible=False, sante=False)
    assert envois[0]["profil"]["formations_citees"] == [f"psup:{i}" for i in range(1, 28)]
    assert len(tour.etat.profil.formations_citees) == 28                  # l'état les garde toutes


@pytest.mark.parametrize("statut, sensible, sante", [(500, False, False), (None, False, False), (200, True, False),
                                                     (200, False, True)])
def test_m_e2_m_s1_aucun_envoi_ni_avis_sur(statut, sensible, sante, allumee, envois):
    """M-E2 (avis v1, ou santé, ou classement en panne compté comme santé), M-S1 (tour sensible) : rien ne part, et le tour
    n'est pas « sûr » pour un oui écrit."""
    tour = _tour_servi([{"projet": "développeur"}])
    sv2._memoire_apres_avis(tour, statut, sensible=sensible, sante=sante)
    assert envois == [] and tour.etat.avis_surs == []


@pytest.mark.parametrize("levier, cas", [("sensible_retenu", (200, True, False))])
def test_levier_sensible_retenu_rougit_m_s1(levier, cas, allumee, envois, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_MEMOIRE", levier)
    sv2._memoire_apres_avis(_tour_servi([{"projet": "développeur"}]), *cas)
    assert envois != []


def test_levier_sante_retenue_rougit_m_s2(allumee, envois, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_MEMOIRE", "sante_retenue")
    sv2._memoire_apres_avis(_tour_servi([{"interets": ["dyslexie", "maths"]}]), 200, sensible=False, sante=False)
    assert "dyslexie" in envois[0]["profil"]["interets"]


def test_envoi_signe_au_secret_dedie(allumee, monkeypatch):
    """5.1 : `CLAIRIERE_MEMOIRE_SECRET`, jamais celui des copies ; secret absent : rien ne part, `memoire_perdue`."""
    from src.relecture import copie
    vus = []
    monkeypatch.setattr(copie, "_poster", lambda url, corps, entete: vus.append((url, entete)) or 204)
    monkeypatch.setenv("CLAIRIERE_SITE_URL", "https://site.test")
    monkeypatch.setenv("CLAIRIERE_COPIE_SECRET", "secret-copie")
    monkeypatch.delenv("CLAIRIERE_MEMOIRE_SECRET", raising=False)
    assert mem.envoyer("{}", attendre=lambda s: None) is None and vus == []
    monkeypatch.setenv("CLAIRIERE_MEMOIRE_SECRET", "secret-memoire")
    assert mem.envoyer("{}", attendre=lambda s: None) == 204
    url, entete = vus[0]
    assert url == "https://site.test/api/v1/moteur/memoire"
    assert entete == copie.signature("{}", int(entete.split(",")[0][2:]), "secret-memoire")


class PipelineQuiNote(PipelineMemoire):
    def repondre(self, message, etat, on_etape=None, memoire=None):
        r = super().repondre(message, etat, on_etape, memoire)
        self.depart = (etat.tour_memoire.depart.regle, etat.profil.commune)
        return r


def test_m_r1_etat_perdu_la_reprise_porte_le_profil(monkeypatch, allumee):
    """M-R1 : levier `profil_perdu` (chaque lecture rend un état neuf), reprise et historique envoyés : le profil de départ
    est la reprise (Lyon), Claire n'a pas à redemander la ville."""
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "profil_perdu")
    p = PipelineQuiNote(NORMAL)
    c = _monter(monkeypatch, p)
    poster(c, charge(), memoire={"v": 1, "allumee": True, "reprise": LYON},
           history=[{"role": "user", "content": "je suis à Lyon"}, {"role": "assistant", "content": "Noté."}])
    assert p.depart == ("reprise", "Lyon")


def test_levier_reprise_ignoree_rougit_m_r1(monkeypatch, allumee):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "profil_perdu")
    monkeypatch.setenv("ORIENTIA_SABOTAGE_MEMOIRE", "reprise_ignoree")
    p = PipelineQuiNote(NORMAL)
    poster(_monter(monkeypatch, p), charge(), memoire={"v": 1, "allumee": True, "reprise": LYON})
    assert p.depart != ("reprise", "Lyon")
