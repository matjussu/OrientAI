"""Contrat C3 (refonte Clairière) côté moteur : `POST /v2/signalements` contre les vecteurs partagés, et les trois
garanties du stockage (clés écrites, un tour une ligne, purge à 12 mois), chacune avec son levier de falsification
(`ORIENTIA_SABOTAGE_PROD`, src/api/signalements.py) qui doit la faire rougir."""
from __future__ import annotations

import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from src.api import server, signalements

VECTEURS = {v["id"]: v for v in json.loads((Path(__file__).resolve().parents[2] / "docs/clairiere/vecteurs/C3-signalements.json")
                                           .read_text(encoding="utf-8"))["vecteurs"]}
MAINTENANT = datetime(2027, 6, 15, 12, 0, tzinfo=timezone.utc)


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SIGNALEMENTS_DIR", str(tmp_path))
    monkeypatch.delenv("ORIENTIA_API_KEY", raising=False)
    monkeypatch.delenv("ORIENTIA_SABOTAGE_PROD", raising=False)
    server._rate_buckets.clear()
    return TestClient(server.app)


def lignes(tmp_path: Path) -> list[dict]:
    f = tmp_path / signalements.FICHIER
    return [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines()] if f.exists() else []


def poster(client, corps):
    return client.post("/v2/signalements", json=corps)


# ───────────────────────────── vecteurs ─────────────────────────────

def test_c3_02_creation(client, tmp_path):
    v = VECTEURS["C3-02"]
    r = poster(client, v["requete"]["corps"])
    assert r.status_code == v["reponse"]["statut"] == 201
    assert sorted(r.json()) == sorted(v["reponse"]["corps_cles"])
    assert [x["id"] for x in lignes(tmp_path)] == [r.json()["id"]]


def test_c3_03_meme_tour_deux_fois(client, tmp_path):
    v = VECTEURS["C3-03"]
    r1, r2 = poster(client, v["requete"]["corps"]), poster(client, v["requete"]["corps"])
    assert [r1.status_code, r2.status_code] == v["reponse"]["statut"]
    assert r1.json()["id"] == r2.json()["id"] and v["reponse"]["meme_id"]
    assert len(lignes(tmp_path)) == 1


@pytest.mark.parametrize("vid", ["C3-04", "C3-05"])
def test_c3_refus(client, tmp_path, vid):
    v = VECTEURS[vid]
    assert poster(client, v["requete"]["corps"]).status_code == v["reponse"]["statut"] == 422
    assert lignes(tmp_path) == []


@pytest.mark.parametrize("cle", ["conversation_id", "tour_id", "motif", "question", "reponse", "version"])
def test_champ_manquant_refuse(client, tmp_path, cle):
    corps = dict(VECTEURS["C3-02"]["requete"]["corps"])
    corps.pop(cle)
    assert poster(client, corps).status_code == 422


def test_plafonds_question_reponse(client):
    corps = dict(VECTEURS["C3-02"]["requete"]["corps"])
    assert poster(client, {**corps, "question": "q" * 4001}).status_code == 422
    assert poster(client, {**corps, "reponse": "r" * 20001}).status_code == 422


# ───────────────────────────── ce qui est écrit ─────────────────────────────

def test_seules_les_cles_du_contrat_sont_ecrites(client, tmp_path):
    corps = {**VECTEURS["C3-02"]["requete"]["corps"], "adresse": "1.2.3.4", "user_agent": "x"}
    poster(client, corps)
    (ligne,) = lignes(tmp_path)
    assert tuple(ligne) == signalements.CLES
    assert {k: ligne[k] for k in signalements.CLES[2:]} == {k: corps[k] for k in signalements.CLES[2:]}


def test_levier_cle_en_trop_rougit(client, tmp_path, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", "cle_en_trop")
    poster(client, VECTEURS["C3-02"]["requete"]["corps"])
    assert tuple(lignes(tmp_path)[0]) != signalements.CLES


def test_levier_doublon_rougit(client, tmp_path, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", "doublon")
    corps = VECTEURS["C3-02"]["requete"]["corps"]
    poster(client, corps), poster(client, corps)
    assert len(lignes(tmp_path)) == 2


# ───────────────────────────── conservation 12 mois ─────────────────────────────

def _ancienne(jours: int) -> dict:
    corps = signalements.Signalement(**VECTEURS["C3-02"]["requete"]["corps"])
    return {"id": f"vieux{jours}", "recu_le": (MAINTENANT - timedelta(days=jours)).isoformat(),
            **{k: getattr(corps, k) for k in signalements.CLES[2:]}, "tour_id": f"t{jours}"}


def test_purge_a_12_mois(tmp_path, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SIGNALEMENTS_DIR", str(tmp_path))
    monkeypatch.delenv("ORIENTIA_SABOTAGE_PROD", raising=False)
    limite = MAINTENANT.replace(year=MAINTENANT.year - 1)
    garde = {**_ancienne(0), "id": "limite", "tour_id": "t-limite", "recu_le": limite.isoformat()}
    hors = {**_ancienne(0), "id": "hors", "tour_id": "t-hors", "recu_le": (limite - timedelta(days=1)).isoformat()}
    onze_mois = _ancienne(334)
    (tmp_path / signalements.FICHIER).write_text("".join(json.dumps(x) + "\n" for x in (hors, garde, onze_mois)),
                                                 encoding="utf-8")
    corps = signalements.Signalement(**{**VECTEURS["C3-02"]["requete"]["corps"], "tour_id": "neuf"})
    signalements.enregistrer(corps, MAINTENANT)
    assert [x["id"] for x in lignes(tmp_path)][:2] == ["limite", onze_mois["id"]]
    assert "hors" not in [x["id"] for x in lignes(tmp_path)] and len(lignes(tmp_path)) == 3


def test_levier_purge_inerte_rougit(tmp_path, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SIGNALEMENTS_DIR", str(tmp_path))
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", "purge_inerte")
    (tmp_path / signalements.FICHIER).write_text(json.dumps(_ancienne(400)) + "\n", encoding="utf-8")
    signalements.enregistrer(signalements.Signalement(**VECTEURS["C3-02"]["requete"]["corps"]), MAINTENANT)
    assert "vieux400" in [x["id"] for x in lignes(tmp_path)]


def test_29_fevrier():
    assert signalements._moins_12_mois(datetime(2028, 2, 29, tzinfo=timezone.utc)) == datetime(2027, 2, 28, tzinfo=timezone.utc)


# ───────────────────────────── écriture mesurée (/health, canary) ─────────────────────────────

def test_controle_ecriture_vert_puis_rouge_en_lecture_seule(tmp_path, monkeypatch):
    """Le contrôle sait échouer : le même dossier passé en lecture seule rend `ok: False` avec la raison (témoin dans
    le même test), et le fichier témoin ne reste pas derrière lui."""
    if os.geteuid() == 0:
        pytest.skip("root écrit dans un dossier en lecture seule : le témoin ne prouverait rien")
    monkeypatch.setenv("ORIENTIA_SIGNALEMENTS_DIR", str(tmp_path))
    vert = signalements.controle_ecriture(force=True)
    assert vert["ok"] is True and list(tmp_path.iterdir()) == []
    tmp_path.chmod(0o500)
    try:
        rouge = signalements.controle_ecriture(force=True)
    finally:
        tmp_path.chmod(0o700)
    assert rouge["ok"] is False and "PermissionError" in rouge["raison"]


def test_controle_ecriture_garde_sa_mesure_cinq_minutes(tmp_path, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SIGNALEMENTS_DIR", str(tmp_path))
    premiere = signalements.controle_ecriture(force=True)
    assert signalements.controle_ecriture() is premiere          # gardée
    monkeypatch.setattr(signalements, "PERIODE_CONTROLE_S", 0)
    assert signalements.controle_ecriture() is not premiere      # périmée : remesurée


def test_health_porte_l_ecriture_en_derniere_cle(client, tmp_path):
    r = client.get("/health")
    corps = r.json()
    assert corps["signalements_ecriture"]["ok"] is True
    # L'intention : `v2` et `mistral_cle`, cherchés par les moniteurs, ne bougent pas. Le contrat comptes ajoute `budget` et `billet` après,
    # le comptage (ordre 2026-11-12-1319) `relecture`, la mémoire de l'élève (CONTRAT-memoire 3.2) `memoire`, la reprise (contrat de
    # reprise, 2) `reprise` en dernier.
    # `fiche_ecole` (ordre 2026-11-21-1625) ajouté en dernier, même convention.
    assert list(corps)[-7:] == ["signalements_ecriture", "budget", "billet", "relecture", "memoire", "reprise", "fiche_ecole"]
    assert r.text.index('"mistral_cle"') < r.text.index('"signalements_ecriture"')
