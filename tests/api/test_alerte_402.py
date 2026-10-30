"""Alerte sur les refus de paiement de Mistral (docs/prod/CONCEPTION-alerte-402.md) : le registre des refus réels, son
relevé par l'enveloppe de comptage, la sonde d'un mot, et `mistral_cle.ok` qui passe à faux. Témoin de falsification :
`ORIENTIA_SABOTAGE_PROD=refus_ignores` doit faire rougir `test_refus_reel_en_cours_rouge`."""
from __future__ import annotations

import httpx
import pytest

from src.api.controle_cle import ControleCle
from src.eval.multiversion.comptage import ClientCompte, RegistreRefus

# Corps réel du 29/10 (results/multiversion/2026-10-29_recette_v2s/v2s__vertical_402_archive.jsonl).
CORPS_402 = ('{"object":"error","message":"Workspace monthly spending limit reached. Increase your workspace limit to '
             'restore access.","type":"billing_workspace_monthly_spending_limit_reached"}')


class Refus(Exception):
    def __init__(self, statut: int):
        super().__init__(f"API error occurred: Status {statut}. Body: {CORPS_402}")
        self.status_code = statut


class Horloge:
    def __init__(self):
        self.t = 0.0

    def __call__(self):
        return self.t


@pytest.fixture(autouse=True)
def env(monkeypatch):
    monkeypatch.setenv("MISTRAL_API_KEY", "cle-factice")
    monkeypatch.setenv("ORIENTIA_CONTROLE_CLE", "1")
    for v in ("ORIENTIA_SABOTAGE_PROD", "ORIENTIA_CONTROLE_CLE_PERIODE_S", "ORIENTIA_CONTROLE_CLE_SONDE",
              "ORIENTIA_REFUS_FENETRE_S"):
        monkeypatch.delenv(v, raising=False)


def modeles(statut=200):
    return lambda url, headers: httpx.Response(statut, request=httpx.Request("GET", url))


def embed(statut):
    appels = []

    def post(url, headers, json):
        appels.append(json)
        return httpx.Response(statut, request=httpx.Request("POST", url))
    post.appels = appels
    return post


# ── Registre ──

def test_refus_puis_succes_eteint():
    h = Horloge()
    r = RegistreRefus(horloge=h)
    r.refus("mistral", 402, "mistral-embed-2312")
    h.t = 5
    assert r.en_cours("mistral", 3600)["statut"] == 402
    r.succes("mistral")
    assert r.en_cours("mistral", 3600) is None


def test_succes_puis_refus_en_cours_et_compte():
    h = Horloge()
    r = RegistreRefus(horloge=h)
    r.succes("mistral")
    h.t = 1
    r.refus("mistral", 402, "mistral-small-2603")
    h.t = 2
    r.refus("mistral", 402, "mistral-embed-2312")
    e = r.en_cours("mistral", 3600)
    assert e == {"statut": 402, "modele": "mistral-embed-2312", "il_y_a_s": 0.0, "nombre": 2}


def test_refus_hors_fenetre_eteint():
    h = Horloge()
    r = RegistreRefus(horloge=h)
    r.refus("mistral", 402, "x")
    h.t = 3600
    assert r.en_cours("mistral", 3600) is None


def test_refus_d_un_autre_fournisseur_ignore():
    r = RegistreRefus()
    r.refus("scaleway", 401, "glm-5.3")
    assert r.en_cours("mistral", 3600) is None


# ── Enveloppe de comptage ──

class SDK:
    def __init__(self, exc=None):
        self.chat = self
        self.embeddings = self
        self._exc = exc

    def complete(self, **kw):
        if self._exc:
            raise self._exc
        return type("R", (), {"usage": None, "choices": []})()

    create = complete


@pytest.mark.parametrize("statut,note", [(402, True), (401, True), (403, True), (429, False), (500, False)])
def test_enveloppe_note_les_refus_de_cle_et_remonte_l_exception(statut, note):
    reg = RegistreRefus()
    c = ClientCompte(SDK(Refus(statut)), registre=reg)
    with pytest.raises(Refus):
        c.embeddings.create(model="mistral-embed-2312", inputs=["x"])
    assert (reg.en_cours("mistral", 3600) is not None) is note


def test_enveloppe_succes_eteint_le_refus():
    reg = RegistreRefus()
    reg.refus("mistral", 402, "x")
    ClientCompte(SDK(), registre=reg).chat.complete(model="mistral-small-2603", messages=[])
    assert reg.en_cours("mistral", 3600) is None


def test_enveloppe_scaleway_ne_touche_pas_la_cle_mistral():
    reg = RegistreRefus()
    c = ClientCompte(SDK(Refus(401)), fournisseur="scaleway", registre=reg)
    with pytest.raises(Refus):
        c.chat.complete(model="glm-5.3", messages=[])
    assert reg.en_cours("mistral", 3600) is None and reg.en_cours("scaleway", 3600)["statut"] == 401


# ── Contrôle de la clé ──

def test_sans_refus_vert_et_cles_en_tete():
    e = ControleCle(get=modeles(200), registre=RegistreRefus()).etat()
    assert list(e)[:2] == ["actif", "ok"] and e["ok"] is True and e["refus_reel"] is None and e["sonde"] is None


def test_refus_reel_en_cours_rouge():
    reg = RegistreRefus()
    reg.refus("mistral", 402, "mistral-embed-2312")
    e = ControleCle(get=modeles(200), registre=reg).etat()
    assert e["ok"] is False and e["statut"] == 402 and e["refus_reel"]["modele"] == "mistral-embed-2312"
    assert list(e)[:2] == ["actif", "ok"]


def test_falsification_refus_ignores(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", "refus_ignores")
    reg = RegistreRefus()
    reg.refus("mistral", 402, "mistral-embed-2312")
    assert ControleCle(get=modeles(200), registre=reg).etat()["ok"] is True   # le test précédent rougirait


def test_sonde_inactive_aucun_embedding():
    post = embed(200)
    ControleCle(get=modeles(200), post=post, registre=RegistreRefus()).etat()
    assert post.appels == []


def test_sonde_402_rouge(monkeypatch):
    monkeypatch.setenv("ORIENTIA_CONTROLE_CLE_SONDE", "1")
    post = embed(402)
    e = ControleCle(get=modeles(200), post=post, registre=RegistreRefus()).etat()
    assert e["ok"] is False and e["statut"] == 402 and e["sonde"] == {"statut": 402}
    assert post.appels == [{"model": "mistral-embed-2312", "input": ["ok"]}]


def test_sonde_200_vert_et_une_par_periode(monkeypatch):
    monkeypatch.setenv("ORIENTIA_CONTROLE_CLE_SONDE", "1")
    h = Horloge()
    post = embed(200)
    c = ControleCle(get=modeles(200), post=post, horloge=h, registre=RegistreRefus())
    assert c.etat()["ok"] is True
    h.t = 599
    c.etat()
    assert len(post.appels) == 1


def test_sonde_falsification_refus_ignores(monkeypatch):
    monkeypatch.setenv("ORIENTIA_CONTROLE_CLE_SONDE", "1")
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", "refus_ignores")
    assert ControleCle(get=modeles(200), post=embed(402), registre=RegistreRefus()).etat()["ok"] is True


def test_sonde_injoignable_ne_rougit_pas(monkeypatch):
    monkeypatch.setenv("ORIENTIA_CONTROLE_CLE_SONDE", "1")

    def panne(url, headers, json):
        raise httpx.ConnectError("réseau coupé")
    e = ControleCle(get=modeles(200), post=panne, registre=RegistreRefus()).etat()
    assert e["ok"] is True and e["sonde"]["statut"].startswith("injoignable")
