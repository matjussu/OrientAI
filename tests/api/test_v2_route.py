"""Route `/v2/answer/stream` contre les vecteurs de `docs/prod/vecteurs_sse_v2.json` (côté back) et gardes du démarrage.

Le pipeline v2 est remplacé par une doublure qui rejoue chaque situation : aucun appel au modèle. Chaque garde a son
levier (`ORIENTIA_SABOTAGE_PROD`) et un test qui doit rougir quand on le pose (règle 9).
"""
from __future__ import annotations

import asyncio
import json
import threading
import time
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from src.api import server
from src.api import v2 as sv2
from src.v2.conversations import Memoire
from src.v2.pipeline import PanneModele

RACINE = Path(__file__).resolve().parents[2]
VECTEURS = {v["id"]: v for v in json.loads((RACINE / "docs/prod/vecteurs_sse_v2.json").read_text(encoding="utf-8"))["vecteurs"]}
SECOURS_VIDE = "Je n'ai pas pu terminer ma réponse à temps. Repose-moi la question, ou précise-la (une formation, une ville), et je reprends."


class Releve:
    appels = ()        # aucun appel compté : le journal par appel lit cette liste (ordre 2026-10-26-1100)

    def par_modele(self):
        return {"zai-glm-5-3": {"appels": 1, "entree": 1000, "sortie": 200, "non_mesures": 0}}


class ClientFaux:
    def nouveau_releve(self):
        return Releve()


class PipelineFaux:
    """Rejoue une situation : étapes émises, puis réponse, panne ou attente."""

    def __init__(self, scenario):
        self.scenario = scenario
        self.vus: list[dict] = []

    def repondre(self, message, etat, on_etape=None):
        s = self.scenario
        self.vus.append({"message": message, "historique": list(etat.historique)})
        for e in s.get("etapes", []):
            on_etape(e)
        if s.get("dormir"):
            time.sleep(s["dormir"])
        if s.get("panne"):
            raise PanneModele("panne simulée")
        etat.historique += [{"role": "user", "content": message}, {"role": "assistant", "content": s.get("reponse", "")}]
        return {"reponse": s.get("reponse", ""), "sources": s.get("sources", []),
                "trace": {"secours": s.get("secours"), "court_circuit": s.get("court_circuit", False),
                          "garantie_adosses": True, "profil_apres": {"commune": "Lille"}, **s.get("trace", {})}}


class OutilsFaux:
    par_id = {"psup:12345": {"intitule": "Licence Informatique", "etablissement": "Université de Lille",
                             "commune": "Villeneuve-d'Ascq"}}


def service(scenario) -> tuple[sv2.ServiceV2, PipelineFaux]:
    p = PipelineFaux(scenario)
    return sv2.ServiceV2(outils=OutilsFaux(), fabriquer=lambda: (ClientFaux(), p), memoire=Memoire(),
                         empreinte={"src_v2_sha": "e7a56e1904ce"}), p


@pytest.fixture
def api(monkeypatch):
    monkeypatch.delenv("ORIENTIA_API_KEY", raising=False)
    monkeypatch.delenv("ORIENTIA_SABOTAGE_PROD", raising=False)
    server._rate_buckets.clear()

    def monter(scenario):
        s, p = service(scenario)
        monkeypatch.setattr(server, "_v2", s)
        return TestClient(server.app), s, p
    return monter


def trames(corps: str) -> list[dict]:
    return [json.loads(b[len("data: "):]) for b in corps.split("\n\n") if b.startswith("data: ")]


def poster(client, question="Quelles licences d'informatique près de Lille ?", cid="0b6f4c1e-5d2a-4e7b-9f3c-2a1d8e6b7c90",
           **extra):
    return client.post("/v2/answer/stream", json={"question": question, "conversation_id": cid, **extra})


def types_attendus(vid: str) -> list[str]:
    return [json.loads(f[len("data: "):])["type"] for f in VECTEURS[vid]["flux"] if f.startswith("data: ")]


# ─────────────────────────── vecteurs ───────────────────────────


def test_v1_nominal_ordre_et_champs(api):
    c, _, _ = api({"etapes": ["je cherche la commune Lille", "je cherche les formations"],
                   "reponse": "Près de Lille, voici ...", "sources": [{"id": "psup:12345", "source_id": "parcoursup:2025"}]})
    r = poster(c)
    assert r.status_code == 200 and r.headers["content-type"].startswith("text/event-stream")
    t = trames(r.text)
    assert [x["type"] for x in t] == types_attendus("V1")
    assert t[2]["sources"][0] == {"source": "parcoursup:2025", "id": "psup:12345", "nom": "Licence Informatique",
                                  "etablissement": "Université de Lille", "ville": "Villeneuve-d'Ascq",
                                  "sources_ids": ["parcoursup:2025"]}
    assert t[3]["content"] == "Près de Lille, voici ..."
    fin = t[4]
    assert fin["version"] == sv2.VERSION == "v2x" and fin["secours"] == "aucun" and fin["court_circuit"] is False
    assert fin["conversation_id"] == "0b6f4c1e-5d2a-4e7b-9f3c-2a1d8e6b7c90" and fin["latency_ms"] >= 0


def test_cout_seulement_sur_demande(api):
    c, _, _ = api({"reponse": "ok"})
    assert "cout_usd" not in trames(poster(c).text)[-1]
    fin = trames(c.post("/v2/answer/stream", headers={"x-orientia-mesure-cout": "1"},
                        json={"question": "Quelles licences ?", "conversation_id": "mesure-cout-01"}).text)[-1]
    assert fin["cout_usd"] == round((1000 * 1.4 + 200 * 4.4) / 1e6, 6) and fin["profil_champs"] == ["commune"]


@pytest.mark.parametrize("version,attendu", [("v2i", ["F7_voie"]), ("v2h", None)])
def test_c6_f06_declenche_mesure_en_v2i(api, monkeypatch, version, attendu):
    """Ordre 2026-10-07-1423, C6 : en v2i, le bloc de mesure du tour porte les contrôles v0.6 qui ont déclenché la
    réécriture (le journal du banc du 07/10 ne portait que `c5_declenche`, toujours False en v2i)."""
    monkeypatch.setattr(sv2, "VERSION", version)
    c, _, _ = api({"reponse": "ok", "trace": {"f06_declenche": ["F7_voie"]}})
    fin = trames(c.post("/v2/answer/stream", headers={"x-orientia-mesure-cout": "1"},
                        json={"question": "Prof de maths ?", "conversation_id": "mesure-f06-01"}).text)[-1]
    assert fin["metiers"].get("f06_declenche") == attendu


def test_v2_court_circuit(api):
    c, _, _ = api({"reponse": "Je réponds aux questions d'orientation.", "court_circuit": True})
    t = trames(poster(c, question="Tu peux me donner une recette de crêpes ?").text)
    assert [x["type"] for x in t] == types_attendus("V2")
    assert t[0]["sources"] == [] and t[-1]["court_circuit"] is True


def test_v3_secours_fiches_n_est_pas_une_erreur(api):
    c, _, _ = api({"etapes": ["je lis 2 fiches"], "reponse": "Tête\n\n- **x**", "secours": "fiches",
                   "sources": [{"id": "psup:27163", "source_id": "parcoursup:2025"}]})
    t = trames(poster(c).text)
    assert [x["type"] for x in t] == ["etape", "sources", "token", "done"]
    assert t[-1]["secours"] == "fiches"


def test_v4_secours_vide_texte_exact(api):
    c, _, _ = api({"reponse": SECOURS_VIDE, "secours": "vide"})
    t = trames(poster(c).text)
    assert [x["type"] for x in t] == types_attendus("V4")
    assert t[1]["content"] == json.loads(VECTEURS["V4"]["flux"][1][len("data: "):])["content"] == SECOURS_VIDE


def test_v5_panne(api):
    c, s, _ = api({"etapes": ["je cherche la commune Rennes"], "panne": True})
    t = trames(poster(c).text)
    assert [x["type"] for x in t] == types_attendus("V5")
    assert t[-1]["code"] == "MODELE_EN_PANNE" and t[-1]["request_id"]


def test_v6_reponse_vide_jamais_done(api):
    c, _, _ = api({"reponse": "   "})
    t = trames(poster(c).text)
    assert [x["type"] for x in t] == ["error"] and t[0]["code"] == "REPONSE_VIDE"


def test_v6_falsification_garde_reponse_vide(api, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", "garde_reponse_vide")
    c, _, _ = api({"reponse": ""})
    t = trames(poster(c).text)
    assert "done" in [x["type"] for x in t]      # le levier casse la garde : c'est ce que le test précédent attrape


def test_v7_budget_depasse_puis_conversation_liberee(api, monkeypatch):
    c, s, _ = api({"etapes": ["je cherche"], "reponse": "tard", "dormir": 1.0})
    s.limite = {**s.limite, "route_s": 0.3}       # ordre 2026-11-02-1710 : lu au démarrage (`src/api/limite_tour.py`)
    t = trames(poster(c).text)
    assert t[-1]["type"] == "error" and t[-1]["code"] == "ORIENTIA_TIMEOUT"
    time.sleep(1.2)                               # le tour abandonné finit dans son fil et rend la conversation
    assert s.prendre("0b6f4c1e-5d2a-4e7b-9f3c-2a1d8e6b7c90")


def test_v8_conversation_occupee(api):
    c, s, _ = api({"reponse": "ok"})
    cid = "0b6f4c1e-5d2a-4e7b-9f3c-2a1d8e6b7c90"
    assert s.prendre(cid)                         # un tour en cours
    r = poster(c, cid=cid)
    assert r.status_code == 409 and r.json()["code"] == "CONVERSATION_OCCUPEE"
    s.rendre(cid)
    assert poster(c, cid=cid).status_code == 200


def test_v8_falsification_verrou_absent(api, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", "verrou_absent")
    c, s, _ = api({"reponse": "ok"})
    cid = "0b6f4c1e-5d2a-4e7b-9f3c-2a1d8e6b7c90"
    assert s.prendre(cid)
    assert poster(c, cid=cid).status_code == 200   # le levier laisse passer : le test précédent le voit


def test_v9_v2_indisponible(api, monkeypatch):
    c, _, _ = api({"reponse": "ok"})
    monkeypatch.setattr(server, "_v2", None)
    monkeypatch.setattr(server, "_v2_raison", "base C absente : /x")
    r = poster(c)
    assert r.status_code == 503 and r.json()["code"] == "V2_INDISPONIBLE"
    h = c.get("/health").json()
    assert h["v2"] == {"ok": False, "raison": "base C absente : /x"}


def test_v10_sans_identifiant(api):
    c, _, _ = api({"reponse": "ok"})
    r = c.post("/v2/answer/stream", json={"question": "Quelles licences a Lille ?"})
    assert r.status_code == 422
    assert c.post("/v2/answer/stream", json={"question": "Quelles licences ?", "conversation_id": "a b"}).status_code == 422


# ─────────────────────────── état et verrou ───────────────────────────


def test_verrou_rendu_meme_si_le_flux_n_est_jamais_lu():
    s, _ = service({"reponse": "ok"})
    cid = "conversation-jamais-lue"

    async def scenario():
        assert s.prendre(cid)
        tour = sv2.lancer(s, "Quelles licences ?", cid, None)   # le flux n'est pas lu
        await tour.tache
    asyncio.run(scenario())
    assert s.prendre(cid)


def test_c4_historique_client_repris_seulement_si_etat_neuf(api):
    c, s, p = api({"reponse": "ok"})
    cid = "conversation-c4-0001"
    hist = [{"role": "user", "content": "Je suis en terminale à Lille"}, {"role": "assistant", "content": "Noté."}]
    poster(c, cid=cid, history=hist)
    assert p.vus[0]["historique"] == hist               # état neuf : l'historique du front est repris
    poster(c, cid=cid, history=[{"role": "user", "content": "autre chose"}])
    assert p.vus[1]["historique"][:2] == hist            # état existant : l'historique client est ignoré


def test_sante_v2(api):
    c, s, _ = api({"reponse": "ok"})
    v2 = c.get("/health").json()["v2"]
    assert v2["ok"] is True and v2["version"] == "v2x" and v2["instances_attendues"] == 1
    assert v2["src_v2_sha"] == "e7a56e1904ce" and "conversations_actives" in v2


def test_sonde_gratuite(api):
    c, _, _ = api({"reponse": "ok"})
    t = trames(c.get("/v2/sonde?duree=1").text)
    assert [x["type"] for x in t] == ["etape", "done"] and t[-1]["latency_ms"] >= 900


# ─────────────────────────── démarrage vérifié par empreinte ───────────────────────────


def test_sha_src_v2_egal_a_celui_du_lanceur():
    import hashlib
    paquet = hashlib.sha256()
    for p in sorted((RACINE / "src/v2").glob("*")):
        if p.is_file() and p.suffix in (".py", ".json"):
            paquet.update(p.name.encode() + p.read_bytes())
    assert sv2.sha_src_v2() == paquet.hexdigest()[:12] == sv2.ATTENDU["src_v2_sha"]


def test_base_alteree_refusee_et_levier(tmp_path, monkeypatch):
    fausse = tmp_path / "base_etape_c.sqlite"
    fausse.write_bytes(b"pas la base mesuree")
    monkeypatch.delenv("ORIENTIA_SABOTAGE_PROD", raising=False)
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    with pytest.raises(sv2.V2Indisponible, match="base_sha256"):
        sv2.verifier_empreintes(fausse)
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", "empreinte_ignoree")
    assert sv2.verifier_empreintes(fausse)["base_sha256"] != sv2.ATTENDU["base_sha256"]   # le levier la laisse passer


def test_base_absente_refusee(tmp_path, monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    with pytest.raises(sv2.V2Indisponible, match="absente"):
        sv2.verifier_empreintes(tmp_path / "absente.sqlite")


def test_levier_de_test_pose_en_prod_refuse(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "profil_perdu")
    with pytest.raises(sv2.V2Indisponible, match="ORIENTIA_SABOTAGE_V2"):
        sv2.verifier_empreintes(sv2.chemin_base())


@pytest.mark.skipif(not (RACINE / "data/processed/base_etape_c.sqlite").exists(), reason="base C absente (hors git)")
def test_vraie_base_acceptee(monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_PROD", raising=False)
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    monkeypatch.delenv("ORIENTIA_BASE_C_PATH", raising=False)
    m = sv2.verifier_empreintes(sv2.chemin_base())
    assert m["base_sha256"] == sv2.ATTENDU["base_sha256"] and m["corpus_sha"] == sv2.ATTENDU["corpus_sha"]
