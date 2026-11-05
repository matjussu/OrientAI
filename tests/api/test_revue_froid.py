"""Revue à froid du serveur des comptes (ordre 2026-11-05-0415). Chaque test a d'abord été joué sur le code d'avant la correction, et y a rougi : relevé dans
le rapport `RAPPORT-revue-froid.md`. Falsification par rejeu sur le commit fautif (mémoire `feedback_falsify_by_replay_on_faulty_commit`)."""
from __future__ import annotations

import asyncio
import json
import time

import pytest
from fastapi.testclient import TestClient

from src.api import avis, budget, garde_filtre, server
from src.api import v2 as sv2
from src.v2.routeur import Routage
from tests.api.test_comptes_l1 import CID, CRISE, FORT, LEGER, NORMAL, QUESTION, SUJET, ClientFaux, Outils, Pipeline, V, charge, monter, poster, service, trames

EN_PANNE = Routage("in_scope", "filtre en erreur : TimeoutError", "fallback_in_scope")


@pytest.fixture(autouse=True)
def env(monkeypatch):
    for nom in ("ORIENTIA_API_KEY", "ORIENTIA_SABOTAGE_PROD", "ORIENTIA_BILLET", "CLAIRIERE_BILLET_SECRET_PRECEDENT", "CLAIRIERE_SITE_URL", "CLAIRIERE_AVIS_SECRET"):
        monkeypatch.delenv(nom, raising=False)
    monkeypatch.setenv("CLAIRIERE_BILLET_SECRET", V["secrets_de_test"]["billet"])
    server._rate_buckets.clear()


def _avis(monkeypatch, pipeline, ch=None) -> tuple[list[dict], list[dict]]:
    envoyes: list[dict] = []
    monkeypatch.setattr(avis, "envoyer", lambda **k: envoyes.append(k))
    monkeypatch.setattr(server, "_v2", service(pipeline))
    r = poster(TestClient(server.app), ch or charge())
    for _ in range(100):
        if envoyes:
            break
        time.sleep(0.01)
    return envoyes, trames(r.text)


class PipelineQuiCasse(Pipeline):
    """Une exception qui n'est pas `PanneModele`, après le filtre : `repondre` ne pose alors aucune trace (`pipeline.py`, seul `except PanneModele`)."""

    def repondre(self, message, etat, on_etape=None):
        etat.messages_eleve.append(message)
        self.classifieur.classify(message, history=None)
        raise RuntimeError("défaut quelconque après le filtre")


def test_detresse_puis_exception_quelconque_reste_sensible(monkeypatch):
    envoyes, t = _avis(monkeypatch, PipelineQuiCasse(FORT))
    assert t[-1]["type"] == "error"
    assert envoyes[0]["fin"] == "erreur" and envoyes[0]["sensible"] is True


def test_exception_sans_detresse_ne_devient_pas_sensible(monkeypatch):
    envoyes, _ = _avis(monkeypatch, PipelineQuiCasse(NORMAL))
    assert envoyes[0]["sensible"] is False


def test_filtre_en_panne_en_complet_la_conversation_ne_s_ecrit_pas(monkeypatch):
    # Sans filtre, personne ne sait si c'est une détresse. La réponse part, mais ce qu'on ignore ne va pas en base.
    envoyes, t = _avis(monkeypatch, Pipeline(EN_PANNE))
    assert t[-1]["type"] == "done" and t[-1]["sensible"] is True
    assert envoyes[0]["sensible"] is True


def test_filtre_en_panne_ne_compte_pas_pour_l_eleve_mais_compte_au_cout():
    # La règle du solde reste celle du contrat : sensible, donc pas commercial ; le coût, lui, reste.
    s = next(x for x in V["soldes"] if x["sensible"] and x["fin"] == "normale" and not x["court_circuit"])
    assert s["commercial"] == 0 and s["cout"] == 1


def test_le_filtre_est_note_meme_en_mode_complet(monkeypatch):
    # La garde note ce que le filtre a dit, sans rien changer au tour : le cerveau répond, comme avant.
    p = Pipeline(NORMAL)
    envoyes, t = _avis(monkeypatch, p)
    assert p.cerveau == 1 and t[-1]["type"] == "done" and t[-1]["sensible"] is False and envoyes[0]["fin"] == "normale"
    assert not isinstance(p.classifieur, garde_filtre.GardeFiltre), "le classifieur doit retrouver sa place à la fin du tour"


def test_done_recu_puis_connexion_fermee_compte_comme_normale(monkeypatch):
    # Le navigateur ferme à la réception de `done` : le générateur est fermé sur son dernier `yield`. L'élève a eu toute sa réponse, sa question compte.
    envoyes: list[dict] = []
    monkeypatch.setattr(avis, "envoyer", lambda **k: envoyes.append(k))
    s, b = service(Pipeline(NORMAL)), server._budget

    async def scenario():
        r = b.ouvrir("gratuit", "complet")
        c = sv2.ContexteTour(reservation=r, budget=b, sujet=SUJET, tour_id="tour-done-00000", avec_billet=True)
        tour = sv2.lancer(s, QUESTION, CID, None, c)
        gen = sv2.flux(s, tour, CID, "tour-done-00000")
        async for bloc in gen:
            texte = bloc.decode() if isinstance(bloc, bytes) else bloc
            if '"type": "done"' in texte or '"type":"done"' in texte:
                break
        await gen.aclose()
        await asyncio.sleep(0.01)
        return tour

    tour = asyncio.run(scenario())
    assert tour.fin == "normale"
    assert envoyes[0]["fin"] == "normale"


@pytest.mark.parametrize("scope,attendu,cerveau", [(NORMAL, "mur", 0), (CRISE, "done", 0), (FORT, "done", 0), (LEGER, "done", 0)], ids=["normal", "crise", "fort", "leger"])
def test_sans_cerveau_en_quota(monkeypatch, scope, attendu, cerveau):
    envoyes, t = _avis(monkeypatch, Pipeline(scope), charge(classe="sans_compte", mode="quota", sans_cerveau=True))
    assert t[-1]["type"] == attendu
    p = server._v2.fabriquer()[1]
    assert p.cerveau == cerveau
    if scope in (FORT, LEGER):
        assert envoyes[0]["fin"] == "aide_seule" and envoyes[0]["sensible"] is True
        assert "".join(x["content"] for x in t if x["type"] == "token").strip()
    if scope is NORMAL:
        assert t[-1]["code"] == "COMPTE_REQUIS"


def test_sans_le_champ_le_mal_etre_va_au_cerveau_comme_le_dit_le_contrat(monkeypatch):
    p = Pipeline(FORT)
    _, t = _avis(monkeypatch, p, charge(mode="quota"))
    assert p.cerveau == 1 and t[-1]["type"] == "done"


def test_sans_cerveau_n_ouvre_rien_en_mode_complet(monkeypatch):
    # Le champ ne vaut que pour le mode `quota` : il ne doit jamais couper un tour payé.
    p = Pipeline(FORT)
    _, t = _avis(monkeypatch, p, charge(mode="complet", sans_cerveau=True))
    assert p.cerveau == 1 and t[-1]["type"] == "done"


@pytest.mark.parametrize("valeur", ["nan", "inf", "-inf"])
def test_plafond_nan_ou_infini_refuse(monkeypatch, valeur):
    # `float("nan") <= 0` est faux, et `depense >= nan` aussi : le budget serait inerte sans une ligne au journal.
    monkeypatch.setenv("ORIENTIA_BUDGET_JOUR_USD", valeur)
    plafond, anomalie = budget.lire_plafond()
    assert plafond == budget.PLAFOND_DEFAUT_USD and anomalie


@pytest.mark.parametrize("contenu", ["[1, 2]", '{"jour": "AUJOURDHUI", "depense_usd": null}', '{"jour": "AUJOURDHUI", "depense_usd": "x"}'])
def test_etat_du_budget_abime_ne_bloque_pas_le_demarrage(tmp_path, contenu):
    # `Budget()` se construit à l'import de `server.py` : une exception ici, et le moteur ne démarre plus.
    jour = budget.Budget(dossier=tmp_path, alerter=lambda *_: None).jour
    (tmp_path / budget.FICHIER).write_text(contenu.replace("AUJOURDHUI", jour), encoding="utf-8")
    b = budget.Budget(dossier=tmp_path, alerter=lambda *_: None)
    assert b.depense == 0.0 and any("illisible" in a for a in b.anomalies)


def test_les_compteurs_de_debit_ne_grossissent_pas_sans_fin(monkeypatch):
    # Un visiteur sans cookie est un sujet neuf à chaque appel : une clé de plus par requête, pour toute la vie du processus.
    server._rate_buckets.clear()
    horloge = {"t": 1000.0}
    monkeypatch.setattr(server.time, "monotonic", lambda: horloge["t"])
    requete = type("R", (), {"headers": {}, "client": None})()
    for i in range(50):
        server._check_rate_limit(requete, sujet=f"sujet-{i}")
    horloge["t"] += server._RATE_LIMIT_WINDOW_S + 1
    monkeypatch.setattr(server, "_RATE_PURGE_TOUS", 10, raising=False)
    for i in range(20):
        server._check_rate_limit(requete, sujet=f"autre-{i}")
    assert len(server._rate_buckets) <= 20


class PipelineMemoire(Pipeline):
    """Note ce que chaque tour trouve dans l'état de la conversation."""

    def __init__(self, scope):
        super().__init__(scope)
        self.vus: list[list[str]] = []

    def repondre(self, message, etat, on_etape=None):
        self.vus.append(list(etat.messages_eleve))
        return super().repondre(message, etat, on_etape)


def test_la_memoire_d_une_conversation_ne_se_lit_pas_depuis_un_autre_sujet(monkeypatch):
    monkeypatch.setattr(avis, "envoyer", lambda **k: None)
    p = PipelineMemoire(NORMAL)
    monkeypatch.setattr(server, "_v2", service(p))
    client = TestClient(server.app)
    poster(client, charge(tour="tourVictimeAAAAAAAAAAAAAAAAAAAAA", sujet="sujetVictimeAAAAAAAAAAAAAAAAAAAA"), question="Je veux tout arrêter, ma question secrète")
    poster(client, charge(tour="tourAttaqueAAAAAAAAAAAAAAAAAAAAA", sujet="sujetAttaqueAAAAAAAAAAAAAAAAAAAA"), question="Rappelle-moi ce que je t'ai écrit")
    assert p.vus[1] == []
    # La même personne garde bien son fil.
    poster(client, charge(tour="tourVictimeBBBBBBBBBBBBBBBBBBBBB", sujet="sujetVictimeAAAAAAAAAAAAAAAAAAAA"), question="Et ensuite ?")
    assert p.vus[2] == ["Je veux tout arrêter, ma question secrète"]


def _signaler(tmp_path, monkeypatch, question, detail=""):
    from src.api import signalements
    monkeypatch.setattr(signalements, "dossier", lambda: tmp_path)
    s = signalements.Signalement(conversation_id="c", tour_id="t", motif="autre", detail=detail, question=question, reponse="Une réponse de Claire.", version="v2v")
    signalements.enregistrer(s)
    return (tmp_path / signalements.FICHIER).read_text(encoding="utf-8")


def test_le_texte_d_une_detresse_signalee_ne_reste_pas(tmp_path, monkeypatch):
    texte = _signaler(tmp_path, monkeypatch, "Je n'ai plus envie de vivre")
    assert "plus envie de vivre" not in texte and "Une réponse de Claire" not in texte and '"tour_id": "t"' in texte


def test_un_signalement_ordinaire_garde_son_texte(tmp_path, monkeypatch):
    texte = _signaler(tmp_path, monkeypatch, "Quelles licences à Lille ?", "Le chiffre est faux")
    assert "Quelles licences à Lille" in texte and "Le chiffre est faux" in texte
