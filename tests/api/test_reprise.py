"""Contrat de reprise (docs/reprise/CONTRACT.md, ordre 2026-11-16-1105) : le tour vit dans le moteur, le flux n'en est qu'une
fenêtre. Vecteurs : docs/reprise/CONTRACT-vecteurs.json (gen_vecteurs_reprise.py), copie à l'octet côté site.

Aucun appel au modèle : pipeline doublé. Chaque garantie a son levier `ORIENTIA_SABOTAGE_PROD` et un test qui exige le
comportement fautif quand on le pose (règle 9).
"""
from __future__ import annotations

import asyncio
import json
import threading
import time
import types
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from src.api import avis, billet, server
from src.api import v2 as sv2
from src.v2.conversations import Memoire

RACINE = Path(__file__).resolve().parents[2]
V = json.loads((RACINE / "docs/reprise/CONTRACT-vecteurs.json").read_text(encoding="utf-8"))
I = V["identites"]
TOUR, SUJET, CID = I["tour_id"], I["sujet"], I["cid"]
QUESTION = "Quelles licences d'informatique près de Lille ?"
REPONSE = "Réponse de vecteur."
B = {v["nom"].split(" ")[0]: v for v in V["billets"]}


class Releve:
    appels = ()

    def par_modele(self):
        return {"zai-glm-5-3": {"appels": 1, "entree": 100_000, "sortie": 0, "non_mesures": 0}}   # 0,14 USD


class ClientFaux:
    def nouveau_releve(self):
        return Releve()


class Pipeline:
    """Deux étapes, puis attend `liberer` : le test choisit quand le tour finit."""

    classifieur = None

    def __init__(self, attendre=False):
        self.liberer = threading.Event()
        if not attendre:
            self.liberer.set()

    def repondre(self, message, etat, on_etape=None):
        for n, outil in ((1, "chercher_formations"), (2, "lire_fiche")):
            on_etape({"moment": "debut", "texte": f"étape {n}", "n": n, "outil": outil})
            on_etape({"moment": "fin", "n": n, "trouve": 1, "texte": ""})
        self.liberer.wait(10)
        return {"reponse": REPONSE, "sources": [], "trace": {"court_circuit": False}}


class Outils:
    par_id: dict = {}


def service(pipeline) -> sv2.ServiceV2:
    return sv2.ServiceV2(outils=Outils(), fabriquer=lambda: (ClientFaux(), pipeline), memoire=Memoire(), empreinte={"src_v2_sha": "x"})


@pytest.fixture(autouse=True)
def env(monkeypatch):
    for nom in ("ORIENTIA_API_KEY", "ORIENTIA_SABOTAGE_PROD", "CLAIRIERE_BILLET_SECRET_PRECEDENT", "CLAIRIERE_SITE_URL",
                "CLAIRIERE_AVIS_SECRET", "ORIENTIA_REPRISE_GARDE_S"):
        monkeypatch.delenv(nom, raising=False)
    monkeypatch.setenv("CLAIRIERE_BILLET_SECRET", V["secrets_de_test"]["billet"])
    monkeypatch.setenv("ORIENTIA_BILLET", "exige")
    monkeypatch.setenv("ORIENTIA_REPRISE", "on")
    # Les billets des vecteurs sont signés à une horloge figée.
    monkeypatch.setattr(billet, "time", types.SimpleNamespace(time=lambda: V["maintenant"], monotonic=time.monotonic))
    server._rate_buckets.clear()
    server._tours._tours.clear()


def types_de(octets: list[bytes]) -> list[str]:
    return [json.loads(t[6:])["type"] for t in octets if t.startswith(b"data: ")]


def trames_http(corps: str) -> list[dict]:
    return [json.loads(b[6:]) for b in corps.split("\n\n") if b.startswith("data: ")]


# ─────────────────────────── Fonctions : lecture, avis, garde ───────────────────────────


def _jouer(scenario, pipeline=None, monkeypatch=None):
    envoyes: list[dict] = []
    monkeypatch.setattr(avis, "envoyer", lambda **k: envoyes.append(k))
    p = pipeline or Pipeline(attendre=True)
    s = service(p)
    b = server._budget

    async def tout():
        c = sv2.ContexteTour(reservation=b.ouvrir("gratuit", "complet"), budget=b, sujet=SUJET, tour_id=TOUR, avec_billet=True)
        s.prendre(CID), s.prendre_sujet(SUJET)
        tour = sv2.lancer(s, QUESTION, CID, None, c)
        sortie = await scenario(s, tour, p)
        await asyncio.wait_for(asyncio.shield(tour.tache), 10)
        if tour.producteur is not None:
            await asyncio.wait_for(asyncio.shield(tour.producteur), 10)
        for _ in range(5):
            await asyncio.sleep(0)
        return tour, sortie

    tour, sortie = asyncio.run(tout())
    return s, tour, sortie, envoyes


async def _lire(gen, n=None) -> list[bytes]:
    """Les `n` premières trames hors keepalive, ou toutes."""
    lu = []
    async for t in gen:
        if t == sv2.KEEPALIVE:
            continue
        lu.append(t)
        if n is not None and len(lu) >= n:
            break
    return lu


async def _attendre(cond, s=5.0):
    fin = time.monotonic() + s
    while not cond():
        assert time.monotonic() < fin, "condition jamais atteinte"
        await asyncio.sleep(0.01)


@pytest.mark.parametrize("v", V["lectures"], ids=lambda v: v["nom"].split(" ")[0])
def test_vecteurs_lecture(v, monkeypatch):
    attendu = [t["type"] for t in v["attendu"]]

    async def scenario(s, tour, p):
        premier = sv2.flux(s, tour, CID, TOUR)
        if "arret_apres" in v:
            lu = await _lire(premier, v["arret_apres"])
            tour.arrete = True
            sv2._signaler(tour)
            lu += await _lire(premier)
            p.liberer.set()
            return lu, None
        await _attendre(lambda: len([g for g, _ in tour.trames if g != "terminale"]) >= min(v["ouvert_apres"], 4))
        if v["ouvert_apres"] >= len(attendu):
            p.liberer.set()
            await _attendre(lambda: tour.termine)
        reprise = sv2.lire(s, tour, CID, reprise=True)
        p.liberer.set()
        return await _lire(premier), await _lire(reprise)

    _, _, (lu, repris), _ = _jouer(scenario, monkeypatch=monkeypatch)
    assert types_de(lu) == attendu
    if repris is not None:
        assert repris == lu, "la reprise rend exactement les trames du premier lecteur"


def test_compte_des_vecteurs():
    # Une preuve sur zéro élément doit échouer.
    assert len(V["billets"]) == 12 and len(V["etats_reprise"]) == 5 and len(V["lectures"]) == 4 and len(V["avis"]) == 7
    assert len(V["introuvables"]) == 10


def test_levier_lecteur_coupe_producteur(monkeypatch):
    """L2 doit rougir : le premier lecteur part avant la fin, et la reprise ne voit plus jamais la fin."""
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", "lecteur_coupe_producteur")

    async def scenario(s, tour, p):
        premier = sv2.flux(s, tour, CID, TOUR)
        await _lire(premier, 2)
        await premier.aclose()
        await _attendre(lambda: tour.termine)
        p.liberer.set()
        return await _lire(sv2.lire(s, tour, CID, reprise=True))

    _, _, repris, _ = _jouer(scenario, monkeypatch=monkeypatch)
    assert "done" not in types_de(repris)


def _avis(v, monkeypatch):
    """Joue le scénario du vecteur d'avis `v` ; rend l'avis envoyé."""
    nom = v["nom"].split(" ")[0]

    async def scenario(s, tour, p):
        premier = sv2.flux(s, tour, CID, TOUR)
        if nom == "V1":
            p.liberer.set()
            await _lire(premier)
        elif nom in ("V2", "V5"):
            await _lire(premier, 2)
            await premier.aclose()
            p.liberer.set()
        elif nom == "V3":
            await _lire(premier, 2)
            await premier.aclose()
            reprise = sv2.lire(s, tour, CID, reprise=True)
            p.liberer.set()
            await _lire(reprise)
        elif nom == "V4":
            await _lire(premier, 2)
            tour.arrete = True
            sv2._signaler(tour)
            await _lire(premier)
            p.liberer.set()

    if v["interrupteur"] == "off":
        monkeypatch.setenv("ORIENTIA_REPRISE", "off")
    _, tour, _, envoyes = _jouer(scenario, monkeypatch=monkeypatch)
    return envoyes


@pytest.mark.parametrize("v", [v for v in V["avis"] if v["variante"] != "B"], ids=lambda v: v["nom"].split(" ")[0])
def test_vecteurs_avis(v, monkeypatch):
    envoyes = _avis(v, monkeypatch)
    assert len(envoyes) == 1, envoyes
    assert {"fin": envoyes[0]["fin"], "texte_envoye": envoyes[0]["texte_envoye"]} == v["attendu_avis"]
    assert envoyes[0]["cout_usd"] == pytest.approx(0.14), "le coût réel entre dans l'avis, élève parti ou non"


def test_levier_avis_quitte(monkeypatch):
    """V2 doit rougir : interrupteur allumé, un tour fini sans lecteur repart en `quitte`."""
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", "avis_quitte")
    v2 = next(v for v in V["avis"] if v["nom"].startswith("V2"))
    assert _avis(v2, monkeypatch)[0]["fin"] == "quitte"


def test_une_seule_ligne_de_tour_quand_l_eleve_part(monkeypatch, caplog):
    import logging

    async def scenario(s, tour, p):
        premier = sv2.flux(s, tour, CID, TOUR)
        await _lire(premier, 2)
        await premier.aclose()
        p.liberer.set()

    with caplog.at_level(logging.INFO, logger="orientia.api.v2"):
        _jouer(scenario, monkeypatch=monkeypatch)
    lignes = [json.loads(r.getMessage()) for r in caplog.records if r.getMessage().startswith("{")]
    tours = [x for x in lignes if "latence_s" in x and x.get("request_id") == TOUR]
    assert len(tours) == 1 and "evenement" not in tours[0] and tours[0]["erreur"] is None
    assert any(x.get("evenement") == "lecteur_ferme_avant_la_fin" for x in lignes)


def test_garde_purge_et_levier(monkeypatch):
    async def scenario(s, tour, p):
        p.liberer.set()
        await _lire(sv2.flux(s, tour, CID, TOUR))

    s, tour, _, _ = _jouer(scenario, monkeypatch=monkeypatch)
    assert sv2.retrouver(s, TOUR) is tour
    tour.fini_a -= sv2.GARDE_REPRISE_S + 1
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", "garde_infinie")
    assert sv2.retrouver(s, TOUR) is tour, "levier : jamais purgé"
    monkeypatch.delenv("ORIENTIA_SABOTAGE_PROD")
    assert sv2.retrouver(s, TOUR) is None


def test_interrupteur_coupe_rien_n_est_garde(monkeypatch):
    monkeypatch.setenv("ORIENTIA_REPRISE", "off")

    async def scenario(s, tour, p):
        p.liberer.set()
        await _lire(sv2.flux(s, tour, CID, TOUR))

    s, _, _, _ = _jouer(scenario, monkeypatch=monkeypatch)
    assert sv2.retrouver(s, TOUR) is None and len(s.gardes) == 0


# ─────────────────────────── Routes : billets et états ───────────────────────────


def _client(monkeypatch):
    envoyes: list[dict] = []
    monkeypatch.setattr(avis, "envoyer", lambda **k: envoyes.append(k))
    s = service(Pipeline())
    monkeypatch.setattr(server, "_v2", s)
    client = TestClient(server.app)
    # Le tour TOUR, lancé et fini par le billet d'envoi des vecteurs (R2 : même charge, sans `usage`).
    r = client.post("/v2/answer/stream", json={"question": QUESTION, "conversation_id": CID},
                    headers={"x-clairiere-billet": B["R2"]["billet"]})
    assert r.status_code == 200 and trames_http(r.text)[-1]["type"] == "done"
    return client, s, trames_http(r.text)


def _poster(client, v):
    return client.post(v["route"], json=v["corps"], headers={"x-clairiere-billet": v["billet"]})


def _code(r):
    try:
        return r.json().get("code")
    except ValueError:
        return None


@pytest.mark.parametrize("v", [v for v in V["billets"] if v["route"] != "/v2/answer/stream"], ids=lambda v: v["nom"].split(" ")[0])
def test_vecteurs_billets_sur_les_routes(v, monkeypatch):
    client, _, envoi = _client(monkeypatch)
    r = _poster(client, v)
    assert r.status_code == v["attendu"]["statut"], r.text
    if v["attendu"]["code"]:
        assert _code(r) == v["attendu"]["code"]
    if r.status_code == 200:
        assert trames_http(r.text) == envoi, "la reprise rend les trames de l'envoi, à l'identique"


def test_vecteur_r4_billet_de_reprise_sur_le_flux(monkeypatch):
    monkeypatch.setattr(server, "_v2", service(Pipeline()))
    r = _poster(TestClient(server.app), {**B["R4"], "corps": {"question": QUESTION, "conversation_id": CID}})
    assert r.status_code == 401 and _code(r) == "BILLET_INVALIDE"


@pytest.mark.parametrize("nom", ["R2", "R3", "A3"])
def test_levier_usage_ignore(nom, monkeypatch):
    client, _, _ = _client(monkeypatch)
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", "usage_ignore")
    assert _poster(client, B[nom]).status_code != 401


def test_levier_usage_ignore_r4(monkeypatch):
    monkeypatch.setattr(server, "_v2", service(Pipeline()))
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", "usage_ignore")
    r = _poster(TestClient(server.app), {**B["R4"], "corps": {"question": QUESTION, "conversation_id": CID}})
    assert r.status_code == 200


def test_levier_reprise_sans_sujet(monkeypatch):
    client, _, _ = _client(monkeypatch)
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", "reprise_sans_sujet")
    assert _poster(client, B["R5"]).status_code == 200


@pytest.mark.parametrize("v", V["etats_reprise"], ids=lambda v: v["nom"].split(" ")[0])
def test_vecteurs_etats(v, monkeypatch):
    if v["tour"] == "en_cours":
        pytest.skip("E2 (tour en cours) est joué par test_vecteurs_lecture, L2 : la route attendrait la fin")
    client, s, _ = _client(monkeypatch)
    if v["interrupteur"] == "off":
        monkeypatch.setenv("ORIENTIA_REPRISE", "off")
    if v["tour"] == "purge":
        s.gardes[TOUR].fini_a -= sv2.GARDE_REPRISE_S + 1
    if v["tour"] == "arrete":
        assert _poster(client, B["A1"]).status_code == 204
    r = _poster(client, B["R1"])
    assert r.status_code == v["attendu"]["statut"]
    if v["attendu"]["code"]:
        assert _code(r) == v["attendu"]["code"]


def test_arret_d_un_tour_fini_ne_change_pas_son_avis(monkeypatch):
    client, _, _ = _client(monkeypatch)
    assert _poster(client, B["A1"]).status_code == 204


@pytest.mark.parametrize("valeur,etat", [("on", "on"), ("", "off"), ("oui", "off")])
def test_health_dit_l_etat_servi(valeur, etat, monkeypatch):
    """Témoin de l'allumage : seule la valeur exacte `on` allume, et /health le dit (le bloc est le dernier, après `memoire`)."""
    monkeypatch.setenv("ORIENTIA_REPRISE", valeur)
    monkeypatch.setattr(server, "_v2", service(Pipeline()))
    corps = TestClient(server.app).get("/health").json()
    assert corps["reprise"]["etat"] == etat and corps["reprise"]["garde_s"] == sv2.GARDE_REPRISE_S
    # `fiche_ecole` (ordre 2026-11-21-1625) ajouté après reprise, en dernier ; reprise reste juste avant.
    assert list(corps)[-2:] == ["reprise", "fiche_ecole"]
