"""Le script de fumée (scripts/prod/fumee_v2.py) contre le vrai serveur FastAPI lancé en local, pipeline v2 doublé :
aucun appel payant. Vérifie qu'il joue le plan, lit le coût, voit la continuité et la concurrence, et qu'il rougit."""
from __future__ import annotations

import json
import socket
import threading
import time

import pytest
import uvicorn

from src.api import server
from src.api import v2 as sv2
from src.v2.conversations import Memoire
from scripts.prod import fumee_v2


class Releve:
    appels = ()        # aucun appel compté : le journal par appel lit cette liste (ordre 2026-10-26-1100)

    def par_modele(self):
        return {"zai-glm-5-3": {"appels": 2, "entree": 20000, "sortie": 3000, "non_mesures": 0}}


class Client:
    def nouveau_releve(self):
        return Releve()


class Pipeline:
    def __init__(self, casse: str | None):
        self.casse = casse

    def repondre(self, message, etat, on_etape=None):
        on_etape("je cherche")
        if "masters" in message:
            time.sleep(1.0)                      # laisse le temps au second appel concurrent d'arriver
        cc = "crêpes" in message
        profil = {"commune": "Lille"} if (etat.historique or "Lille" in message) and self.casse != "profil_perdu" else {}
        etat.historique += [{"role": "user", "content": message}, {"role": "assistant", "content": "ok"}]
        return {"reponse": "Réponse de test.", "sources": [],
                "trace": {"court_circuit": cc, "garantie_adosses": self.casse != "garantie_rouge",
                          "garantie_citations": True, "profil_apres": profil}}


def _port() -> int:
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


@pytest.fixture
def serveur(monkeypatch):
    def lancer(casse=None):
        monkeypatch.setenv("ORIENTIA_API_KEY", "cle-de-test")
        server._rate_buckets.clear()
        monkeypatch.setattr(server, "_RATE_LIMIT_MAX", 100)
        p = Pipeline(casse)
        monkeypatch.setattr(server, "_v2", sv2.ServiceV2(outils=None, fabriquer=lambda: (Client(), p), memoire=Memoire(),
                                                         empreinte={"src_v2_sha": "e7a56e1904ce"}))
        port = _port()
        srv = uvicorn.Server(uvicorn.Config(server.app, host="127.0.0.1", port=port, lifespan="off", log_level="error"))
        fil = threading.Thread(target=srv.run, daemon=True)
        fil.start()
        while not srv.started:
            time.sleep(0.05)
        lancer.arreter = lambda: (setattr(srv, "should_exit", True), fil.join(5))
        return f"http://127.0.0.1:{port}"
    yield lancer
    if hasattr(lancer, "arreter"):
        lancer.arreter()


def test_fumee_verte_sur_un_serveur_sain(serveur, tmp_path):
    url = serveur()
    sortie = tmp_path / "fumee.json"
    assert fumee_v2.main(["--url", url, "--sortie", str(sortie)]) == 0
    r = json.loads(sortie.read_text(encoding="utf-8"))
    assert r["r2_sur_ce_qui_est_joue"] is True and len(r["tours"]) == len(fumee_v2.PLAN)
    assert r["gratuits"]["sans_cle"] == 401 and r["gratuits"]["sans_id"] == 422
    assert r["cout_total_usd"] == round(len(fumee_v2.PLAN) * (20000 * 1.4 + 3000 * 4.4) / 1e6, 4)


def test_fumee_rougit_sur_une_garantie_rouge(serveur, tmp_path):
    url = serveur("garantie_rouge")
    assert fumee_v2.main(["--url", url, "--sortie", str(tmp_path / "f.json")]) == 1


def test_fumee_rougit_sur_un_profil_perdu(serveur, tmp_path):
    url = serveur("profil_perdu")
    sortie = tmp_path / "f.json"
    assert fumee_v2.main(["--url", url, "--sortie", str(sortie)]) == 1
    assert any("continuité" in e for t in json.loads(sortie.read_text())["tours"] for e in t["ecarts"])


def test_fumee_s_arrete_au_seuil(serveur, tmp_path):
    url = serveur()
    assert fumee_v2.main(["--url", url, "--sortie", str(tmp_path / "f.json"), "--arret-usd", "0.05"]) == 2


def test_plafond_au_dela_de_1_usd_refuse(tmp_path):
    assert fumee_v2.main(["--url", "http://x", "--sortie", str(tmp_path / "f.json"), "--arret-usd", "1.5"]) == 1
