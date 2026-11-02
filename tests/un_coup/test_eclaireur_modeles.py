"""Essai d'autres modèles (ordre 2026-11-02-1825). Aucun appel d'API : SDK et transport factices.

Garanties :
- M1 : le plan part sur le modèle du plan, tout le reste sur celui de la rédaction, chacun avec son réglage ;
- M2 : un appel à un modèle essayé est journalisé comme un appel au cerveau, avec jetons et premier texte, sinon le
  contrôle d'artefacts arrête le banc ;
- M3 : le transport lit le flux de Mistral (blocs thinking et text) : le texte final ne contient pas la réflexion, le
  premier texte ne compte pas la réflexion ;
- M4 : les ids d'appels d'outils sont rendus acceptables par Mistral, sans toucher aux ids déjà bons ;
- M5 : la garde compte Large 4 deux fois, et un refus de Mistral arrête le banc au tour même.
"""
from __future__ import annotations

import json
from types import SimpleNamespace

import httpx
import pytest

from src.api.flux_scaleway import TransportFlux, _parts
from src.eval.multiversion import comptage
from src.un_coup import eclaireur as ec
from src.un_coup import eclaireur_modeles as em
from src.v2.pipeline import EtatConversation, Pipeline
from tests.test_v2 import FiltreFaux, _msg
from tests.un_coup.test_pipeline_un_coup import PLAN, OutilsTrouve


class SdkFaux:
    def __init__(self, reponses, nom, flux=None):
        self.reponses, self.nom, self.demandes, self.flux = list(reponses), nom, [], flux
        self.chat, self.embeddings = self, object()

    def complete(self, **kw):
        self.demandes.append(kw)
        r = self.reponses.pop(0)
        if self.flux is not None:      # ce que le transport mesure à chaque appel
            self.flux.mesure = {"premier_octet_s": 0.5, "silence_max_s": 0.5,
                                "premier_texte_s": 0.8 if r.choices[0].message.content else None}
        r.model = kw["model"]
        r.usage = SimpleNamespace(prompt_tokens=1000, completion_tokens=100)
        return r


class CerveauFaux:
    """Le client du service : `chat` répond GLM 5.3, relevé partagé."""

    def __init__(self, reponses=()):
        self.sdk = SdkFaux(reponses, "scaleway")
        self.chat, self.embeddings = self, object()
        self.releve = None

    def nouveau_releve(self):
        self.releve = comptage.Releve()
        self.releve.fournisseurs = []
        return self.releve

    def complete(self, **kw):
        r = self.sdk.complete(**kw)
        self.releve.fournisseurs.append({"fournisseur": "scaleway", "secondes": 1.0, "entree": 1000, "sortie": 100})
        return r


def _pipeline(brain, sdk_essai, nom, flux=None):
    client = em.ClientModeles(brain, sdk_essai, flux)
    base = Pipeline(brain, outils=OutilsTrouve(), classifieur=FiltreFaux(), sommeil=lambda s: None, modele=em.GLM)
    return client, em.bras_modeles(base, client, (nom,))[nom]


@pytest.fixture(autouse=True)
def _sans_refus(monkeypatch):
    monkeypatch.setattr(comptage, "REFUS", comptage.RegistreRefus())


def test_m1_chaque_role_a_son_modele_et_son_reglage():
    brain = CerveauFaux([_msg(appels=PLAN)])
    sdk = SdkFaux([_msg("Le BUT info [[psup:7596]] est une bonne piste.")], "mistral")
    client, p = _pipeline(brain, sdk, "m")
    client.nouveau_releve()
    p.repondre("le BUT info de Lens c'est jouable ?", EtatConversation())
    assert [d["model"] for d in brain.sdk.demandes] == [em.GLM]
    assert "reasoning_effort" not in brain.sdk.demandes[0]
    assert [d["model"] for d in sdk.demandes] == [em.FLASH]
    assert sdk.demandes[0]["reasoning_effort"] == "high"
    assert p.modele == em.GLM, "le modèle de base est rétabli après l'appel"


def test_m1_relance_et_dernier_appel_sur_le_modele_de_redaction():
    sdk = SdkFaux([_msg(appels=PLAN), _msg(appels=PLAN), _msg("Le BUT info [[psup:7596]] est une bonne piste.")], "mistral")
    client, p = _pipeline(CerveauFaux(), sdk, "l4")
    client.nouveau_releve()
    r = p.repondre("le BUT info de Lens c'est jouable ?", EtatConversation())
    assert [d["model"] for d in sdk.demandes] == [em.LARGE] * 3
    assert all(d["reasoning_effort"] == "high" for d in sdk.demandes)
    assert [a["role"] for a in r["trace"]["appels_modele"]] == ["plan", "redaction", "redaction_apres_relance"]
    assert r["trace"]["un_coup"]["modele_plan"] == em.LARGE


def test_m2_appel_journalise_et_tour_complet_pour_le_controle(tmp_path):
    flux = SimpleNamespace(mesure=None)
    sdk = SdkFaux([_msg(appels=PLAN), _msg("Le BUT info [[psup:7596]] est une bonne piste.")], "mistral", flux)
    client, p = _pipeline(CerveauFaux(), sdk, "l4", flux)
    t = ec.jouer_tour(client, p, "l4", {"id": "V-X-01.0", "question": "le BUT info de Lens c'est jouable ?"}, 0)
    assert t["erreur"] is None
    assert [a["fournisseur"] for a in t["appels"]] == ["mistral", "mistral"]
    assert t["appariement_sur"] is True
    assert t["usage"][em.LARGE]["entree"] == 2000
    assert t["cout_facture_usd"] == pytest.approx((2000 * 0.7 + 200 * 2.1) / 1e6)
    assert t["premier_mot_s"] is not None and ec.manques(t) == []


def test_m2_le_controle_rougit_si_le_premier_texte_manque_sur_un_flux():
    t = {"reponse": "x", "reponse_designee": "x", "messages_eleve": ["q"], "appels": [
        {"entree": 1, "sortie": 1, "fournisseur": "mistral", "role": "redaction", "premier_octet_s": 0.5}],
        "valeurs": [], "ids_rendus": [], "cout_facture_usd": 0.1, "appariement_sur": True, "bras": "l4",
        "trace": {"un_coup": {}}, "premier_mot_s": None}
    assert any("premier mot" in m for m in ec.manques(t))


def test_m2_echec_journalise_et_remonte():
    class Refus(Exception):
        status_code = 402
    class SdkRefus:
        embeddings = object()
        def __init__(self):
            self.chat = self
        def complete(self, **kw):
            raise Refus("Workspace monthly spending limit reached")
    s = SdkRefus()
    client = em.ClientModeles(CerveauFaux(), s)
    r = client.nouveau_releve()
    with pytest.raises(Refus):
        client.chat.complete(model=em.LARGE, messages=[])
    assert r.fournisseurs[-1]["echec"] == "HTTP 402"
    assert comptage.REFUS.en_cours("mistral", 3600)["statut"] == 402


def _sse(morceaux):
    return b"".join(b"data: " + json.dumps(m).encode() + b"\n\n" for m in morceaux) + b"data: [DONE]\n\n"


class TransportFaux(httpx.BaseTransport):
    def __init__(self, contenu):
        self.contenu, self.corps = contenu, None

    def handle_request(self, request):
        self.corps = json.loads(request.read())
        return httpx.Response(200, content=self.contenu, request=request)


FLUX_MISTRAL = [
    {"model": em.LARGE, "choices": [{"index": 0, "delta": {"role": "assistant", "content": ""}}]},
    {"model": em.LARGE, "choices": [{"index": 0, "delta": {"content": [
        {"type": "thinking", "thinking": [{"type": "text", "text": "je réfléchis"}]}]}}]},
    {"model": em.LARGE, "choices": [{"index": 0, "delta": {"content": "Le BUT "}}]},
    {"model": em.LARGE, "choices": [{"index": 0, "delta": {"content": [{"type": "text", "text": "est sélectif."}]},
                                     "finish_reason": "stop"}],
     "usage": {"prompt_tokens": 10, "completion_tokens": 5, "completion_tokens_details": {"reasoning_tokens": 3}}},
]


def test_m3_flux_de_mistral_rassemble_sans_la_reflexion():
    interne = TransportFaux(_sse(FLUX_MISTRAL))
    t = TransportFlux(interne, options_flux={})
    rep = t.handle_request(httpx.Request("POST", "https://x/v1/chat/completions", json={"model": em.LARGE},
                                         extensions={"timeout": {"read": 30}}))
    d = json.loads(rep.content)
    assert d["choices"][0]["message"]["content"] == "Le BUT est sélectif."
    assert "réfléchis" not in d["choices"][0]["message"]["content"]
    assert d["choices"][0]["message"]["reasoning_content"] == "je réfléchis"
    assert d["usage"]["completion_tokens_details"]["reasoning_tokens"] == 3
    assert "stream_options" not in interne.corps, "non essayé chez Mistral : ne pas l'envoyer"


def _mesure(morceaux):
    t = TransportFlux(TransportFaux(_sse(morceaux)), options_flux={})
    t.handle_request(httpx.Request("POST", "https://x/v1/chat/completions", json={}, extensions={"timeout": {"read": 30}}))
    return t.mesure


def test_m3_premier_texte_ne_compte_pas_la_reflexion():
    assert _mesure(FLUX_MISTRAL[:2])["premier_texte_s"] is None, "de la réflexion seule n'est pas un premier mot"
    assert _mesure(FLUX_MISTRAL)["premier_texte_s"] is not None
    assert _parts(FLUX_MISTRAL[1]["choices"][0]["delta"]["content"]) == ("", "je réfléchis")


def test_m3_scaleway_garde_ses_options_de_flux():
    interne = TransportFaux(_sse(FLUX_MISTRAL))
    TransportFlux(interne).handle_request(httpx.Request("POST", "https://x/v1/chat/completions", json={},
                                                        extensions={"timeout": {"read": 30}}))
    assert interne.corps["stream_options"] == {"include_usage": True}


def test_m4_ids_rendus_acceptables_sans_toucher_aux_bons():
    bon, mauvais = "lecture01", "chatcmpl-tool-abc123"
    msgs = [{"role": "assistant", "content": "", "tool_calls": [{"id": bon, "type": "function", "function": {"name": "a", "arguments": "{}"}},
                                                                {"id": mauvais, "type": "function", "function": {"name": "b", "arguments": "{}"}}]},
            {"role": "tool", "name": "a", "tool_call_id": bon, "content": "x"},
            {"role": "tool", "name": "b", "tool_call_id": mauvais, "content": "y"}]
    avant = json.dumps(msgs)
    out = em._ids_mistral(msgs)
    assert json.dumps(msgs) == avant, "les messages reçus ne bougent pas"
    assert out[0]["tool_calls"][0]["id"] == bon and out[1]["tool_call_id"] == bon
    assert em.ID_MISTRAL.match(out[0]["tool_calls"][1]["id"])
    assert out[0]["tool_calls"][1]["id"] == out[2]["tool_call_id"]


def test_m5_garde_compte_large_4_deux_fois():
    t = {"cout_facture_usd": 0.1, "usage": {em.LARGE: {"entree": 10_000, "sortie": 1_000}}}
    assert em.cout_garde(t) == pytest.approx(0.1 + (10_000 * 0.7 + 1_000 * 2.1) / 1e6)
    assert em.cout_garde({"cout_facture_usd": 0.1, "usage": {em.FLASH: {"entree": 10_000, "sortie": 1_000}}}) == 0.1


def test_m5_refus_de_mistral_arrete_au_tour_meme(tmp_path, monkeypatch):
    joues = []
    def tour(client, pipeline, bras, q, rang):
        joues.append((q["id"], bras))
        comptage.REFUS.refus("mistral", 402, "mistral-embed-2312")     # le repli lexical : le tour réussit quand même
        return {"id": q["id"], "bras": bras, "erreur": None, "latence_s": 1.0, "premier_mot_s": 1.0, "cout_facture_usd": 0.01}
    monkeypatch.setattr(ec, "jouer_tour", tour)
    monkeypatch.setattr(ec, "manques", lambda t: [])
    qs = [{"id": f"V-X-0{i}.0", "question": "q"} for i in range(3)]
    b = ec.jouer(None, {"l4": None, "f": None}, qs, tmp_path, 2.5, log=lambda s: None, noms=("l4", "f"),
                 cout_garde=em.cout_garde, arret_externe=em.refus_mistral)
    assert len(joues) == 1, "le banc s'arrête au premier tour refusé"
    assert "refus de Mistral" in b["arret"]


def test_m5_alternance_equilibree_sur_les_bras_du_banc():
    noms = tuple(em.BRAS)
    assert ec.ordre(0, noms) == ["l4", "f", "m"] and ec.ordre(1, noms) == ["f", "m", "l4"]
    assert ec.ordre(0) == ["prod", "a1", "a2"], "l'éclaireur A ne change pas"


@pytest.mark.parametrize("nom", list(em.BRAS))
def test_reglages_du_banc_sont_ceux_de_la_regle(nom):
    plan, eff_plan, red, eff_red = em.BRAS[nom]
    assert eff_red == "high" and red in em.MODELES_ESSAI
    assert plan in (em.LARGE, em.FLASH, em.GLM)
