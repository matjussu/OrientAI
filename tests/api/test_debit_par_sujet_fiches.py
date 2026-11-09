"""B368 : la limite de débit des fiches et des signalements compte par élève (sujet du billet), plus par sortie de Vercel.

Avant, le relais n'envoyait aucun billet sur ces routes et le moteur comptait par `x-forwarded-for`, c'est-à-dire par
l'adresse de la fonction Vercel (mesure du 16/10, `limite-de-debit-phase1.md` du site) : 60 fiches et 10 signalements par
minute pour tous les élèves d'une même sortie. Toutes les requêtes ci-dessous viennent de la même adresse (celle du client
de test), comme celles du relais.

Levier (règle 9) : `ORIENTIA_SABOTAGE_PROD=debit_par_adresse`, le sujet est ignoré ; le second élève doit alors prendre 429.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from src.api import billet, server, signalements

V = json.loads((Path(__file__).resolve().parents[2] / "docs/comptes/CONTRACT-vecteurs.json").read_text(encoding="utf-8"))
C3 = {v["id"]: v for v in json.loads((Path(__file__).resolve().parents[2] / "docs/clairiere/vecteurs/C3-signalements.json")
                                     .read_text(encoding="utf-8"))["vecteurs"]}


@pytest.fixture(autouse=True)
def env(monkeypatch, tmp_path):
    for nom in ("ORIENTIA_API_KEY", "ORIENTIA_SABOTAGE_PROD", "ORIENTIA_BILLET", "CLAIRIERE_BILLET_SECRET_PRECEDENT"):
        monkeypatch.delenv(nom, raising=False)
    monkeypatch.setenv("CLAIRIERE_BILLET_SECRET", V["secrets_de_test"]["billet"])
    monkeypatch.setenv("ORIENTIA_SIGNALEMENTS_DIR", str(tmp_path))
    # Fiches : `_v2` absent rend 503 après la limite, donc 503 = passé, 429 = limité, sans base ni modèle.
    monkeypatch.setattr(server, "_v2", None)
    server._rate_buckets.clear()


@pytest.fixture
def client():
    return TestClient(server.app)


def entete(sujet: str) -> dict:
    t = int(time.time())
    ch = {"v": 1, "tour_id": f"t-{sujet}", "sujet": sujet, "cid": f"c-{sujet}", "classe": "gratuit", "mode": "complet",
          "iat": t, "exp": t + 200}
    return {"x-clairiere-billet": billet.signer(ch)}


def fiches(client, sujet: str | None):
    return client.get("/v2/fiches?ids=psup:1", headers=entete(sujet) if sujet else {}).status_code


def signaler(client, sujet: str | None, i: int):
    corps = {**C3["C3-02"]["requete"]["corps"], "tour_id": f"tour-signal-{sujet}-{i:04d}"}
    return client.post("/v2/signalements", json=corps, headers=entete(sujet) if sujet else {}).status_code


def _remplir_fiches(client, sujet):
    assert [fiches(client, sujet) for _ in range(server._FICHES_RATE_MAX)] == [503] * server._FICHES_RATE_MAX
    assert fiches(client, sujet) == 429


def test_fiches_deux_eleves_meme_adresse_comptes_a_part(client):
    _remplir_fiches(client, "eleve-aaaaaa")
    assert fiches(client, "eleve-bbbbbb") == 503


def test_fiches_sans_billet_compte_par_adresse(client):
    """La console relaie sans billet : elle garde le compteur de l'adresse, séparé de ceux des élèves."""
    _remplir_fiches(client, None)
    assert fiches(client, "eleve-aaaaaa") == 503


def test_fiches_sans_billet_acceptees_en_exige(client, monkeypatch):
    monkeypatch.setenv("ORIENTIA_BILLET", "exige")
    assert fiches(client, None) == 503


def test_fiches_billet_faux_refuse(client):
    t = int(time.time())
    faux = billet.signer({"v": 1, "tour_id": "t", "sujet": "x", "cid": "c", "classe": "gratuit", "mode": "complet",
                          "iat": t, "exp": t + 200}, "autre-secret")
    assert client.get("/v2/fiches?ids=psup:1", headers={"x-clairiere-billet": faux}).status_code == 401


def test_signalements_deux_eleves_meme_adresse_comptes_a_part(client):
    n = server._SIGNALEMENTS_RATE_MAX
    assert [signaler(client, "eleve-aaaaaa", i) for i in range(n)] == [201] * n
    assert signaler(client, "eleve-aaaaaa", n) == 429
    assert signaler(client, "eleve-bbbbbb", 0) == 201


def test_levier_debit_par_adresse_rougit(client, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", "debit_par_adresse")
    _remplir_fiches(client, "eleve-aaaaaa")
    assert fiches(client, "eleve-bbbbbb") == 429
    server._rate_buckets.clear()
    n = server._SIGNALEMENTS_RATE_MAX
    assert [signaler(client, "eleve-aaaaaa", i) for i in range(n)] == [201] * n
    assert signaler(client, "eleve-bbbbbb", 0) == 429
