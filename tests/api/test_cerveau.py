"""Fournisseur du cerveau (ordre 2026-10-20-1015, `src/api/cerveau.py`) : Scaleway, Mistral en secours appel par appel.

Garanties, chacune avec son levier (`ORIENTIA_SABOTAGE_CERVEAU`, règle 9) et un test qui rougit quand on le pose :
- B1 : une erreur de Scaleway de la liste (5xx, 429, 423, 401, 402, 403, 404, 410, réseau) rejoue l'appel chez Mistral, même demande
  (levier `bascule_absente`) ;
- B2 : un dépassement de temps n'est jamais rejoué (P1 du lot C) (levier `depassement_rejoue`) ;
- B3 : le modèle rendu par Mistral en secours est contrôlé (levier `modele_secours_non_controle`) ;
- B4 : sans `ORIENTIA_CERVEAU`, le service construit le client et le pipeline d'avant. Structurelle (branche du code),
  vérifiée par le type du client, le modèle du pipeline et le serveur de chaque client construit ;
- B5 : `/health` dit le fournisseur actif et le canary rougit sur un choix dégradé ou un levier posé.
Le levier `scaleway_en_panne` simule la panne de Scaleway sans réseau : il sert au banc éclaireur et au test de bout en
bout ci-dessous. Aucun appel d'API.
"""
from __future__ import annotations

import json
import logging
from types import SimpleNamespace

import httpx
import mistralai.client as mistral_client
import pytest
from mistralai.client import errors

from scripts.prod.canary_health import ATTENDU, ecarts, ecarts_cerveau
from src.api import cerveau
from src.api import v2 as sv2
from src.eval.multiversion.comptage import ClientCompte
from src.v2.pipeline import MODELE, SERVEUR, EtatConversation, PanneModele, Pipeline
from tests.test_v2 import FiltreFaux, OutilsFaux


@pytest.fixture(autouse=True)
def propre(monkeypatch):
    for k in ("ORIENTIA_CERVEAU", "SCALEWAY_API_KEY", "ORIENTIA_SABOTAGE_CERVEAU"):
        monkeypatch.delenv(k, raising=False)


def reponse(modele, texte="Réponse.", entree=100, sortie=20):
    return SimpleNamespace(model=modele, usage=SimpleNamespace(prompt_tokens=entree, completion_tokens=sortie),
                           choices=[SimpleNamespace(message=SimpleNamespace(content=texte, tool_calls=None),
                                                    finish_reason="stop")])


def http(statut):
    req = httpx.Request("POST", "https://api.scaleway.ai/v1/chat/completions")
    return errors.SDKError("API error occurred", httpx.Response(statut, request=req, text="x"), "x")


class SdkFaux:
    """Un fournisseur : rend (ou lève) ses issues dans l'ordre, relève chaque demande."""

    def __init__(self, *issues):
        self.issues, self.recus = list(issues), []
        self.chat = self
        self.embeddings = SimpleNamespace(create=self._embed)

    def complete(self, **kw):
        self.recus.append(kw)
        issue = self.issues.pop(0)
        if isinstance(issue, Exception):
            raise issue
        return issue

    def _embed(self, **kw):
        self.recus.append(kw)
        return SimpleNamespace(usage=SimpleNamespace(prompt_tokens=5, completion_tokens=None), data=[])


class Horloge:
    def __init__(self, pas=0.0):
        self.t, self.pas = 0.0, pas

    def __call__(self):
        self.t += self.pas
        return self.t


def client(scaleway, mistral, pas=0.0):
    return cerveau.ClientCerveau(mistral, scaleway, horloge=Horloge(pas))


MESSAGES = [{"role": "system", "content": "s"}, {"role": "user", "content": "q"}]
DEMANDE = {"model": cerveau.MODELE_SCALEWAY, "messages": MESSAGES, "temperature": 0.3, "tools": [{"t": 1}],
           "tool_choice": "auto", "timeout_ms": 120_000}


# ─────────────────────────── choix du fournisseur ───────────────────────────


def test_choix_par_defaut_mistral():
    assert cerveau.choix() == {"demande": "mistral", "actif": "mistral", "anomalie": None}


def test_choix_scaleway_avec_cle(monkeypatch):
    monkeypatch.setenv("ORIENTIA_CERVEAU", "scaleway")
    monkeypatch.setenv("SCALEWAY_API_KEY", "cle-factice")
    assert cerveau.choix() == {"demande": "scaleway", "actif": "scaleway", "anomalie": None}


def test_choix_degrade_sert_mistral_et_le_dit(monkeypatch):
    monkeypatch.setenv("ORIENTIA_CERVEAU", "scaleway")
    c = cerveau.choix()
    assert c["actif"] == "mistral" and c["anomalie"] == "SCALEWAY_API_KEY absente"
    monkeypatch.setenv("SCALEWAY_API_KEY", "cle-factice")
    monkeypatch.setenv("ORIENTIA_CERVEAU", "scalway")
    c = cerveau.choix()
    assert c["actif"] == "mistral" and "inconnue" in c["anomalie"]


# ─────────────────────────── B1 : bascule ───────────────────────────


def test_scaleway_sert_sans_toucher_mistral():
    scw, mis = SdkFaux(reponse("glm-5.3")), SdkFaux()
    c = client(scw, mis)
    r = c.chat.complete(**DEMANDE)
    assert r.model == "glm-5.3" and mis.recus == [] and scw.recus == [DEMANDE]
    assert c.releve.fournisseurs == [{"fournisseur": "scaleway", "secondes": 0.0, "entree": 100, "cache": None,
                                      "sortie": 20, "raisonnement": None, "fin": "stop"}]
    assert set(c.releve.par_modele()) == {"glm-5.3"}


@pytest.mark.parametrize("erreur", [http(500), http(502), http(503), http(429), http(423), http(401), http(403),
                                    http(402), http(404), http(410),
                                    httpx.ConnectError("refus"), httpx.RemoteProtocolError("coupé"),
                                    errors.NoResponseError()])
def test_b1_erreur_de_la_liste_bascule_chez_mistral(erreur):
    scw, mis = SdkFaux(erreur), SdkFaux(reponse(MODELE, sortie=30))
    c = client(scw, mis)
    r = c.chat.complete(**DEMANDE)
    # Même demande, nom de Mistral ; la réponse est présentée sous le nom demandé, le fournisseur réel est relevé.
    assert mis.recus == [{**DEMANDE, "model": MODELE}]
    assert r.model == cerveau.MODELE_SCALEWAY
    f = c.releve.fournisseurs
    assert [x["fournisseur"] for x in f] == ["scaleway", "mistral"] and "echec" in f[0] and f[1]["secours"]
    # Le comptage se fait sous le nom réel : le coût du secours est celui de Mistral.
    assert c.releve.par_modele() == {MODELE: {"appels": 1, "entree": 100, "sortie": 30, "non_mesures": 0}}


def test_b1_falsification_bascule_absente(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_CERVEAU", "bascule_absente")
    scw, mis = SdkFaux(http(503)), SdkFaux(reponse(MODELE))
    with pytest.raises(errors.SDKError):       # le test précédent aurait rougi
        client(scw, mis).chat.complete(**DEMANDE)
    assert mis.recus == []


@pytest.mark.parametrize("statut", [400, 422])
def test_erreur_de_demande_ne_bascule_pas(statut):
    """404 a quitté cette liste le 24/11 (compte Scaleway supprimé, arbitrage de Jarvis, `cerveau.STATUTS_BASCULE`)."""
    scw, mis = SdkFaux(http(statut)), SdkFaux(reponse(MODELE))
    with pytest.raises(errors.SDKError):
        client(scw, mis).chat.complete(**DEMANDE)
    assert mis.recus == []


def test_secours_recoit_le_temps_restant():
    scw, mis = SdkFaux(http(503)), SdkFaux(reponse(MODELE))
    client(scw, mis, pas=1.5).chat.complete(**DEMANDE)        # l'échec de Scaleway a pris 1,5 s
    assert mis.recus[0]["timeout_ms"] == 120_000 - 1_500


def test_secours_sans_temps_restant_n_est_pas_appele():
    scw, mis = SdkFaux(http(503)), SdkFaux(reponse(MODELE))
    with pytest.raises(errors.SDKError):
        client(scw, mis, pas=200.0).chat.complete(**DEMANDE)
    assert mis.recus == []


def test_les_deux_en_echec_remonte_l_erreur_de_mistral():
    scw, mis = SdkFaux(http(503)), SdkFaux(http(502))
    c = client(scw, mis)
    with pytest.raises(errors.SDKError) as e:
        c.chat.complete(**DEMANDE)
    assert e.value.status_code == 502 and e.value.__cause__.status_code == 503
    assert [x["echec"] for x in c.releve.fournisseurs] == ["HTTP 503", "HTTP 502"]


def test_filtre_et_embedding_restent_chez_mistral():
    scw, mis = SdkFaux(), SdkFaux(reponse("mistral-small-2603"))
    c = client(scw, mis)
    c.chat.complete(model="mistral-small-2603", messages=MESSAGES)
    c.embeddings.create(model="mistral-embed-2312", inputs=["q"])
    assert scw.recus == [] and [k["model"] for k in mis.recus] == ["mistral-small-2603", "mistral-embed-2312"]
    assert set(c.releve.par_modele()) == {"mistral-small-2603", "mistral-embed-2312"}
    assert c.releve.fournisseurs == []        # seuls les appels au cerveau y figurent


def test_nouveau_releve_vide_les_deux_compteurs():
    scw, mis = SdkFaux(reponse("glm-5.3")), SdkFaux(reponse("mistral-small-2603"))
    c = client(scw, mis)
    c.chat.complete(**DEMANDE)
    c.chat.complete(model="mistral-small-2603", messages=MESSAGES)
    r = c.nouveau_releve()
    assert r.par_modele() == {} and r.fournisseurs == [] and c.mistral.releve is c.scaleway.releve is r


def test_appel_non_enveloppe_refuse():
    with pytest.raises(AttributeError):
        client(SdkFaux(), SdkFaux()).models


# ─────────────────────────── B2 : P1, pas de rejeu d'un dépassement ───────────────────────────


def test_b2_depassement_chez_scaleway_ne_bascule_pas():
    scw, mis = SdkFaux(httpx.ReadTimeout("lent")), SdkFaux(reponse(MODELE))
    c = client(scw, mis)
    with pytest.raises(httpx.ReadTimeout):
        c.chat.complete(**DEMANDE)
    assert mis.recus == [] and c.releve.fournisseurs[0]["echec"] == "ReadTimeout"


def test_b2_falsification_depassement_rejoue(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_CERVEAU", "depassement_rejoue")
    scw, mis = SdkFaux(httpx.ReadTimeout("lent")), SdkFaux(reponse(MODELE))
    client(scw, mis).chat.complete(**DEMANDE)
    assert len(mis.recus) == 1                 # le test précédent aurait rougi


# ─────────────────────────── B3 : modèle du secours contrôlé ───────────────────────────


def test_b3_secours_qui_rend_un_autre_modele_est_une_panne():
    scw, mis = SdkFaux(http(503)), SdkFaux(reponse("mistral-medium-2604"))
    with pytest.raises(PanneModele, match="secours"):
        client(scw, mis).chat.complete(**DEMANDE)


def test_b3_falsification_modele_secours_non_controle(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_CERVEAU", "modele_secours_non_controle")
    scw, mis = SdkFaux(http(503)), SdkFaux(reponse("mistral-medium-2604"))
    assert client(scw, mis).chat.complete(**DEMANDE).model == cerveau.MODELE_SCALEWAY   # passé sans contrôle


# ─────────────────────────── bout en bout : le vrai pipeline ───────────────────────────


def _pipeline(c):
    return Pipeline(c, outils=OutilsFaux(), classifieur=FiltreFaux(), sommeil=lambda s: None,
                    modele=cerveau.MODELE_SCALEWAY)


def test_pipeline_servi_par_scaleway():
    c = client(SdkFaux(reponse("glm-5.3", "Je n'ai pas encore lu de fiche.")), SdkFaux())
    r = _pipeline(c).repondre("question", EtatConversation())
    assert r["reponse"] == "Je n'ai pas encore lu de fiche."
    assert r["trace"]["appels_modele"][0]["modele_rendu"] == "glm-5.3"


def test_pipeline_aboutit_quand_scaleway_tombe(monkeypatch):
    """Le levier simule la panne avant tout réseau : le pipeline ne voit rien, la réponse vient de Mistral."""
    monkeypatch.setenv("ORIENTIA_SABOTAGE_CERVEAU", "scaleway_en_panne")
    scw, mis = SdkFaux(), SdkFaux(reponse(MODELE, "Je n'ai pas encore lu de fiche."))
    c = client(scw, mis)
    r = _pipeline(c).repondre("question", EtatConversation())
    assert r["reponse"] == "Je n'ai pas encore lu de fiche." and scw.recus == []
    assert [x["fournisseur"] for x in c.releve.fournisseurs] == ["scaleway", "mistral"]
    assert c.releve.fournisseurs[0]["echec"] == "HTTP 503" and not r["trace"].get("appels_coupes")


def test_pipeline_sans_bascule_tombe_en_panne(monkeypatch):
    """Témoin du précédent : sans bascule, la même panne coûte 3 essais puis une panne remontée à l'élève."""
    monkeypatch.setenv("ORIENTIA_SABOTAGE_CERVEAU", "bascule_absente")
    p = _pipeline(client(SdkFaux(http(503), http(503), http(503)), SdkFaux()))
    p.echeance_s = None
    with pytest.raises(PanneModele):
        p.repondre("question", EtatConversation())


# ─────────────────────────── B4 : fabrique ───────────────────────────


class OutilsLot:
    conversation = fil = metiers_actif = metiers_v06 = lot_v2 = memoire = True


@pytest.fixture
def serveurs(monkeypatch):
    construits: list[str | None] = []
    origine = mistral_client.Mistral.__init__

    def espion(self, *a, **k):
        construits.append(k.get("server_url"))
        return origine(self, *a, **k)
    monkeypatch.setattr(mistral_client.Mistral, "__init__", espion)
    monkeypatch.setenv("MISTRAL_API_KEY", "cle-factice")
    return construits


def test_b4_sans_variable_le_client_d_avant(serveurs):
    c, p = sv2.fabrique_mistral(OutilsLot())()
    assert type(c) is ClientCompte and p.modele == MODELE == "zai-glm-5-3" and serveurs == [SERVEUR]


def test_b4_scaleway_client_du_cerveau(serveurs, monkeypatch):
    monkeypatch.setenv("ORIENTIA_CERVEAU", "scaleway")
    monkeypatch.setenv("SCALEWAY_API_KEY", "cle-factice")
    c, p = sv2.fabrique_mistral(OutilsLot())()
    assert type(c) is cerveau.ClientCerveau and p.modele == "glm-5.3"
    # Deux points d'accès, tous deux en UE (Scaleway : région Paris), jamais le défaut du SDK (api.mistral.ai).
    assert serveurs == [SERVEUR, cerveau.SERVEUR_SCALEWAY]


def test_b4_cle_absente_reste_chez_mistral(serveurs, monkeypatch):
    monkeypatch.setenv("ORIENTIA_CERVEAU", "scaleway")
    c, p = sv2.fabrique_mistral(OutilsLot())()
    assert type(c) is ClientCompte and p.modele == MODELE and serveurs == [SERVEUR]


def test_cout_du_cerveau_scaleway_connu():
    assert sv2.cout_usd({"glm-5.3": {"entree": 1_000_000, "sortie": 1_000_000}}) == round(2.0205 + 6.1738, 6)


# ─────────────────────────── B5 : /health, journal, canary ───────────────────────────


def _service(choix):
    from src.v2.conversations import Memoire
    return sv2.ServiceV2(outils=None, fabriquer=lambda: None, memoire=Memoire(), empreinte={"src_v2_sha": "x"},
                         cerveau=choix)


def test_b5_sante_dit_le_fournisseur_et_le_secours_en_dernier():
    s = _service({"demande": "scaleway", "actif": "scaleway", "anomalie": None}).sante()
    # Ordre 2026-11-02-1515 : le bloc `verificateur` vient après `cerveau`, ajouté en dernier à son tour.
    assert list(s)[0] == "ok" and list(s)[-3:] == ["cerveau", "verificateur", "limite_tour"]
    assert s["cerveau"] == {"actif": "scaleway", "modele": "glm-5.3", "serveur": cerveau.SERVEUR_SCALEWAY,
                            "secours": {"fournisseur": "mistral", "modele": MODELE, "serveur": SERVEUR},
                            "silence_s": 15.0, "demande": "scaleway", "anomalie": None, "sabotage": None}
    assert _service({"demande": "mistral", "actif": "mistral", "anomalie": None}).sante()["cerveau"]["secours"] is None


ATT = json.loads(ATTENDU.read_text(encoding="utf-8"))


def test_b5_canary_accepte_les_deux_fournisseurs():
    for choix in ({"demande": "mistral", "actif": "mistral", "anomalie": None},
                  {"demande": "scaleway", "actif": "scaleway", "anomalie": None}):
        sain = {"ok": True, "v2": {**ATT["v2"], **{k: _service(choix).sante()[k] for k in ("cerveau", "verificateur", "limite_tour")}},
                "signalements_ecriture": {"ok": True}}
        assert ecarts(sain, ATT) == []


def test_b5_canary_rougit_sur_chaque_ecart(monkeypatch):
    permis = ATT["cerveaux_permis"]
    sain = _service({"demande": "scaleway", "actif": "scaleway", "anomalie": None}).sante()["cerveau"]
    assert ecarts_cerveau(None, permis)
    assert ecarts_cerveau({**sain, "actif": "openai"}, permis)
    assert ecarts_cerveau({**sain, "secours": None}, permis)
    assert ecarts_cerveau({**sain, "anomalie": "SCALEWAY_API_KEY absente"}, permis)
    monkeypatch.setenv("ORIENTIA_SABOTAGE_CERVEAU", "scaleway_en_panne")
    assert ecarts_cerveau(cerveau.sante({"demande": "scaleway", "actif": "scaleway", "anomalie": None}), permis)


def test_journal_porte_le_fournisseur_de_chaque_appel(caplog):
    f = [{"fournisseur": "scaleway", "secondes": 0.4, "echec": "HTTP 503"},
         {"fournisseur": "mistral", "secondes": 9.1, "secours": True, "motif": "HTTP 503"}]
    with caplog.at_level(logging.INFO, logger="orientia.api.v2"):
        sv2._journal("rid", "conversation-1", 0.0, r={"trace": {}, "fournisseurs_cerveau": f}, usage={})
        sv2._journal("rid", "conversation-1", 0.0, erreur="MODELE_EN_PANNE", fournisseurs=f[:1])
        sv2._journal("rid", "conversation-1", 0.0, r={"trace": {}}, usage={})
    lignes = [json.loads(r.getMessage()) for r in caplog.records]
    assert [x["cerveau"] for x in lignes] == [f, f[:1], None]
