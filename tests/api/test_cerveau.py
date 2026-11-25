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
    for k in ("ORIENTIA_CERVEAU", "ORIENTIA_CERVEAU_SECOURS", "SCALEWAY_API_KEY", "ORIENTIA_SABOTAGE_CERVEAU"):
        monkeypatch.delenv(k, raising=False)
    # Registre des refus réels, partagé par tout le processus (`comptage.REFUS`, lu par le contrôle de la clé Mistral) :
    # sous Mistral principal, les tests de bascule font refuser Mistral en 401, 402, 403 ; sans registre neuf, ces refus
    # rougissaient `tests/api/test_controle_cle.py` joué après ce fichier (suite de #351, 24/11, 3 échecs).
    from src.eval.multiversion import comptage
    monkeypatch.setattr(comptage, "REFUS", comptage.RegistreRefus())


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
    assert cerveau.choix() == {"demande": "mistral", "actif": "mistral", "secours": None, "anomalie": None}


def test_choix_scaleway_avec_cle(monkeypatch):
    monkeypatch.setenv("ORIENTIA_CERVEAU", "scaleway")
    monkeypatch.setenv("SCALEWAY_API_KEY", "cle-factice")
    assert cerveau.choix() == {"demande": "scaleway", "actif": "scaleway", "secours": "mistral", "anomalie": None}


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
    """Depuis l'inversion (ordre 2026-11-24-0720), le fichier d'empreintes exige un secours : Mistral sert avec Scaleway
    en secours ; Mistral seul rougit (`test_inv_b5_canary_exige_un_secours`)."""
    for choix in ({"demande": "mistral", "actif": "mistral", "secours": "scaleway", "anomalie": None},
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


# ─────────────────── Inversion : Mistral principal, Scaleway en secours (ordre 2026-11-24-0720) ───────────────────
# Mêmes garanties B1 à B5, dans l'autre sens, chacune avec son levier ; B4 reste : sans `ORIENTIA_CERVEAU_SECOURS`,
# le client d'avant (tests B4 ci-dessus, inchangés).


def client_inverse(mistral, scaleway, pas=0.0):
    return cerveau.ClientCerveau(mistral, scaleway, horloge=Horloge(pas), principal="mistral")


DEMANDE_M = {**DEMANDE, "model": MODELE}


def test_inv_choix_mistral_avec_secours_scaleway(monkeypatch):
    monkeypatch.setenv("ORIENTIA_CERVEAU_SECOURS", "scaleway")
    monkeypatch.setenv("SCALEWAY_API_KEY", "cle-factice")
    assert cerveau.choix() == {"demande": "mistral", "actif": "mistral", "secours": "scaleway", "anomalie": None}
    monkeypatch.setenv("ORIENTIA_CERVEAU", "mistral")
    assert cerveau.choix()["secours"] == "scaleway"


@pytest.mark.parametrize("env, motif", [
    ({"ORIENTIA_CERVEAU_SECOURS": "scaleway"}, "SCALEWAY_API_KEY absente"),
    ({"ORIENTIA_CERVEAU_SECOURS": "scalway", "SCALEWAY_API_KEY": "k"}, "inconnue"),
    ({"ORIENTIA_CERVEAU_SECOURS": "mistral", "SCALEWAY_API_KEY": "k"}, "inconnue"),
])
def test_inv_secours_impossible_sert_mistral_seul_et_le_dit(monkeypatch, env, motif):
    for k, v in env.items():
        monkeypatch.setenv(k, v)
    c = cerveau.choix()
    assert c["actif"] == "mistral" and c["secours"] is None and motif in c["anomalie"]


def test_inv_secours_sous_scaleway_reste_mistral(monkeypatch):
    monkeypatch.setenv("ORIENTIA_CERVEAU", "scaleway")
    monkeypatch.setenv("SCALEWAY_API_KEY", "k")
    monkeypatch.setenv("ORIENTIA_CERVEAU_SECOURS", "scaleway")
    c = cerveau.choix()
    assert c["actif"] == "scaleway" and c["secours"] == "mistral" and "toujours Mistral" in c["anomalie"]


def test_inv_principal_inconnu_refuse():
    with pytest.raises(ValueError):
        cerveau.ClientCerveau(SdkFaux(), SdkFaux(), principal="openai")


def test_inv_mistral_sert_sans_toucher_scaleway():
    mis, scw = SdkFaux(reponse(MODELE)), SdkFaux()
    c = client_inverse(mis, scw)
    r = c.chat.complete(**DEMANDE_M)
    assert r.model == MODELE and scw.recus == [] and mis.recus == [DEMANDE_M]
    assert c.releve.fournisseurs == [{"fournisseur": "mistral", "secondes": 0.0, "entree": 100, "cache": None,
                                      "sortie": 20, "raisonnement": None, "fin": "stop"}]
    assert set(c.releve.par_modele()) == {MODELE}


@pytest.mark.parametrize("erreur", [http(500), http(502), http(503), http(429), http(423), http(401), http(403),
                                    http(402), http(404), http(410),
                                    httpx.ConnectError("refus"), httpx.RemoteProtocolError("coupé"),
                                    errors.NoResponseError()])
def test_inv_b1_erreur_de_la_liste_bascule_chez_scaleway(erreur):
    mis, scw = SdkFaux(erreur), SdkFaux(reponse("glm-5.3", sortie=30))
    c = client_inverse(mis, scw)
    r = c.chat.complete(**DEMANDE_M)
    # Même demande, nom de Scaleway ; la réponse est présentée sous le nom demandé (Mistral), le fournisseur réel relevé.
    assert scw.recus == [{**DEMANDE_M, "model": "glm-5.3"}]
    assert r.model == MODELE
    f = c.releve.fournisseurs
    assert [x["fournisseur"] for x in f] == ["mistral", "scaleway"] and "echec" in f[0] and f[1]["secours"]
    # Comptage sous le nom réel : le secours coûte au tarif de Scaleway (glm-5.3), l'échec de Mistral ne coûte rien.
    assert c.releve.par_modele() == {"glm-5.3": {"appels": 1, "entree": 100, "sortie": 30, "non_mesures": 0}}


def test_inv_b1_falsification_bascule_absente(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_CERVEAU", "bascule_absente")
    mis, scw = SdkFaux(http(503)), SdkFaux(reponse("glm-5.3"))
    with pytest.raises(errors.SDKError):       # le test précédent aurait rougi
        client_inverse(mis, scw).chat.complete(**DEMANDE_M)
    assert scw.recus == []


@pytest.mark.parametrize("statut", [400, 422])
def test_inv_erreur_de_demande_ne_bascule_pas(statut):
    mis, scw = SdkFaux(http(statut)), SdkFaux(reponse("glm-5.3"))
    with pytest.raises(errors.SDKError):
        client_inverse(mis, scw).chat.complete(**DEMANDE_M)
    assert scw.recus == []


def test_inv_secours_recoit_le_temps_restant():
    mis, scw = SdkFaux(http(503)), SdkFaux(reponse("glm-5.3"))
    client_inverse(mis, scw, pas=2.0).chat.complete(**DEMANDE_M)
    assert scw.recus[0]["timeout_ms"] == 120_000 - 2_000


def test_inv_les_deux_en_echec_remonte_l_erreur_de_scaleway():
    mis, scw = SdkFaux(http(503)), SdkFaux(http(402))
    c = client_inverse(mis, scw)
    with pytest.raises(errors.SDKError) as e:
        c.chat.complete(**DEMANDE_M)
    assert e.value.status_code == 402 and e.value.__cause__.status_code == 503
    assert [(x["fournisseur"], x["echec"]) for x in c.releve.fournisseurs] == [("mistral", "HTTP 503"),
                                                                             ("scaleway", "HTTP 402")]


def test_inv_filtre_et_embedding_restent_chez_mistral_sans_bascule():
    """Le filtre n'est pas le cerveau : son refus remonte tel quel, Scaleway n'a pas ce modèle."""
    mis, scw = SdkFaux(http(503), reponse("mistral-small-2603")), SdkFaux()
    c = client_inverse(mis, scw)
    with pytest.raises(errors.SDKError):
        c.chat.complete(model="mistral-small-2603", messages=MESSAGES)
    c.chat.complete(model="mistral-small-2603", messages=MESSAGES)
    c.embeddings.create(model="mistral-embed-2312", inputs=["q"])
    assert scw.recus == [] and c.releve.fournisseurs == []


def test_inv_b2_depassement_chez_mistral_ne_bascule_pas():
    mis, scw = SdkFaux(httpx.ReadTimeout("lent")), SdkFaux(reponse("glm-5.3"))
    c = client_inverse(mis, scw)
    with pytest.raises(httpx.ReadTimeout):
        c.chat.complete(**DEMANDE_M)
    assert scw.recus == [] and c.releve.fournisseurs == [{"fournisseur": "mistral", "secondes": 0.0,
                                                          "echec": "ReadTimeout"}]


def test_inv_b2_falsification_depassement_rejoue(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_CERVEAU", "depassement_rejoue")
    mis, scw = SdkFaux(httpx.ReadTimeout("lent")), SdkFaux(reponse("glm-5.3"))
    client_inverse(mis, scw).chat.complete(**DEMANDE_M)
    assert len(scw.recus) == 1                 # le test précédent aurait rougi


def test_inv_b3_secours_qui_rend_un_autre_modele_est_une_panne():
    mis, scw = SdkFaux(http(503)), SdkFaux(reponse("glm-4.6"))
    with pytest.raises(PanneModele, match="secours"):
        client_inverse(mis, scw).chat.complete(**DEMANDE_M)


def test_inv_b3_falsification_modele_secours_non_controle(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_CERVEAU", "modele_secours_non_controle")
    mis, scw = SdkFaux(http(503)), SdkFaux(reponse("glm-4.6"))
    assert client_inverse(mis, scw).chat.complete(**DEMANDE_M).model == MODELE    # passé sans contrôle


def test_inv_appel_non_journalise_falsifie_le_journal(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_CERVEAU", "appel_non_journalise")
    c = client_inverse(SdkFaux(reponse(MODELE)), SdkFaux())
    c.chat.complete(**DEMANDE_M)
    assert c.releve.fournisseurs == []         # `test_inv_mistral_sert_sans_toucher_scaleway` aurait rougi


def _pipeline_inverse(c):
    return Pipeline(c, outils=OutilsFaux(), classifieur=FiltreFaux(), sommeil=lambda s: None, modele=MODELE)


def test_inv_pipeline_aboutit_quand_mistral_tombe(monkeypatch):
    """Le levier simule la panne de Mistral avant tout réseau : le pipeline ne voit rien, la réponse vient de Scaleway."""
    monkeypatch.setenv("ORIENTIA_SABOTAGE_CERVEAU", "mistral_en_panne")
    mis, scw = SdkFaux(), SdkFaux(reponse("glm-5.3", "Je n'ai pas encore lu de fiche."))
    c = client_inverse(mis, scw)
    r = _pipeline_inverse(c).repondre("question", EtatConversation())
    assert r["reponse"] == "Je n'ai pas encore lu de fiche." and mis.recus == []
    assert [x["fournisseur"] for x in c.releve.fournisseurs] == ["mistral", "scaleway"]
    assert c.releve.fournisseurs[0]["echec"] == "HTTP 503"
    assert r["trace"]["appels_modele"][0]["modele_rendu"] == MODELE


def test_inv_pipeline_sans_bascule_tombe_en_panne(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_CERVEAU", "bascule_absente")
    p = _pipeline_inverse(client_inverse(SdkFaux(http(503), http(503), http(503)), SdkFaux()))
    p.echeance_s = None
    with pytest.raises(PanneModele):
        p.repondre("question", EtatConversation())


def test_inv_b4_fabrique_mistral_avec_secours(serveurs, monkeypatch):
    monkeypatch.setenv("ORIENTIA_CERVEAU", "mistral")
    monkeypatch.setenv("ORIENTIA_CERVEAU_SECOURS", "scaleway")
    monkeypatch.setenv("SCALEWAY_API_KEY", "cle-factice")
    c, p = sv2.fabrique_mistral(OutilsLot())()
    assert type(c) is cerveau.ClientCerveau and c.principal == "mistral" and c.secours == "scaleway"
    assert p.modele == MODELE == "zai-glm-5-3" and serveurs == [SERVEUR, cerveau.SERVEUR_SCALEWAY]


def test_inv_b4_secours_sans_cle_client_d_avant(serveurs, monkeypatch):
    monkeypatch.setenv("ORIENTIA_CERVEAU_SECOURS", "scaleway")
    c, p = sv2.fabrique_mistral(OutilsLot())()
    assert type(c) is ClientCompte and p.modele == MODELE and serveurs == [SERVEUR]


def test_inv_b5_sante_dit_le_secours_scaleway():
    s = _service({"demande": "mistral", "actif": "mistral", "secours": "scaleway", "anomalie": None}).sante()
    assert s["cerveau"] == {"actif": "mistral", "modele": MODELE, "serveur": SERVEUR,
                            "secours": {"fournisseur": "scaleway", "modele": "glm-5.3",
                                        "serveur": cerveau.SERVEUR_SCALEWAY, "silence_s": 15.0},
                            # B685 : l'actif porte le silence et le débit minimal de son transport en flux.
                            "silence_s": 15.0,
                            "debit": {"jetons_s": 20.0, "fenetre_s": 20.0, "caracteres_min": 1548,
                                      "reel": {"jetons_s": 10.0, "fenetre_s": 60.0, "caracteres_min": 2322}},
                            "demande": "mistral", "anomalie": None, "sabotage": None}
    # Sans secours, la forme d'avant, à l'octet (B4).
    assert _service({"demande": "mistral", "actif": "mistral", "anomalie": None}).sante()["cerveau"] == {
        "actif": "mistral", "modele": MODELE, "serveur": SERVEUR, "secours": None, "demande": "mistral",
        "anomalie": None, "sabotage": None}


def test_inv_b5_canary_exige_un_secours():
    permis = ATT["cerveaux_permis"]
    assert ATT["exige_secours"] is True
    inverse = cerveau.sante({"demande": "mistral", "actif": "mistral", "secours": "scaleway", "anomalie": None})
    seul = cerveau.sante({"demande": "mistral", "actif": "mistral", "secours": None, "anomalie": None})
    direct = cerveau.sante({"demande": "scaleway", "actif": "scaleway", "anomalie": None})
    assert ecarts_cerveau(inverse, permis, True) == [] and ecarts_cerveau(direct, permis, True) == []
    assert ecarts_cerveau(seul, permis, True)                      # Mistral sans secours : rouge
    assert ecarts_cerveau(seul, permis, False) == []               # sans l'exigence : comme avant
    assert ecarts_cerveau({**inverse, "secours": {**inverse["secours"], "fournisseur": "mistral"}}, permis, True)
    sain = {"ok": True, "v2": {**ATT["v2"], "cerveau": inverse,
                               **{k: _service({"demande": "mistral", "actif": "mistral", "anomalie": None}).sante()[k]
                                  for k in ("verificateur", "limite_tour")}},
            "signalements_ecriture": {"ok": True}}
    assert ecarts(sain, ATT) == []
    assert ecarts({**sain, "v2": {**sain["v2"], "cerveau": seul}}, ATT)


def test_inv_journal_porte_le_secours_scaleway(caplog):
    mis, scw = SdkFaux(http(402)), SdkFaux(reponse("glm-5.3"))
    c = client_inverse(mis, scw)
    c.chat.complete(**DEMANDE_M)
    with caplog.at_level(logging.INFO, logger="orientia.api.v2"):
        sv2._journal("rid", "conversation-1", 0.0, r={"trace": {}}, usage={}, releve=c.releve)
    ligne = json.loads(caplog.records[-1].getMessage())
    assert ligne["cerveau"] == [{"fournisseur": "mistral", "secondes": 0.0, "echec": "HTTP 402"},
                                {"fournisseur": "scaleway", "secondes": 0.0, "secours": True, "motif": "HTTP 402"}]
    assert [a["fournisseur"] for a in ligne["appels"]] == ["mistral", "scaleway"]
