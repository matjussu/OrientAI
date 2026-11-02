"""Journal par appel (ordre 2026-10-26-1100, go de Matteo 13470) : la ligne de journal d'un tour porte une entrée par
appel au cerveau (`appels`), avec ses jetons, son cache, son raisonnement et sa raison de fin, échecs et secours
compris ; un tour coupé par `ORIENTIA_TIMEOUT` journalise ce qu'il a consommé, et sa fin dans le fil écrit une seconde
ligne.

Garanties, chacune avec son levier (règle 9) et un test qui rougit quand on le pose :
- J1 : chaque appel abouti chez Scaleway a son entrée, avec son cache (`ORIENTIA_SABOTAGE_CERVEAU` =
  `appel_non_journalise`, `appel_sans_cache`) ;
- J2 : la coupure par `ORIENTIA_TIMEOUT` journalise les appels et l'usage déjà faits (`ORIENTIA_SABOTAGE_PROD` =
  `coupure_sans_releve`) ;
- J3 : le fil d'un tour coupé va au bout et consomme encore ; sa fin écrit une seconde ligne avec tout le tour
  (`ORIENTIA_SABOTAGE_PROD` = `fin_apres_flux_non_journalisee`).
Aucun appel d'API : les fournisseurs sont des doublures.
"""
from __future__ import annotations

import asyncio
import json
import logging
import time
from types import SimpleNamespace

import pytest

from src.api import cerveau
from src.api import v2 as sv2
from src.eval.multiversion.comptage import ClientCompte
from src.v2.conversations import Memoire
from src.v2.pipeline import MODELE
from tests.api.test_cerveau import DEMANDE, MESSAGES, SdkFaux, client, http

CID = "0b6f4c1e-5d2a-4e7b-9f3c-2a1d8e6b7c90"


@pytest.fixture(autouse=True)
def propre(monkeypatch):
    for k in ("ORIENTIA_CERVEAU", "SCALEWAY_API_KEY", "ORIENTIA_SABOTAGE_CERVEAU", "ORIENTIA_SABOTAGE_PROD",
              "ORIENTIA_V2_STREAM_TIMEOUT_S"):
        monkeypatch.delenv(k, raising=False)


def reponse(modele, entree, cache, sortie, raisonnement, cree=None, fin="stop"):
    """Usage dans la forme rendue par le SDK (sonde du 26/10) : les deux blocs de détail sont des dict."""
    prompt = {"cached_tokens": cache, **({"created_cache_tokens": cree} if cree is not None else {})}
    usage = SimpleNamespace(prompt_tokens=entree, completion_tokens=sortie, prompt_tokens_details=prompt,
                            completion_tokens_details={"reasoning_tokens": raisonnement})
    return SimpleNamespace(model=modele, usage=usage,
                           choices=[SimpleNamespace(message=SimpleNamespace(content="R.", tool_calls=None),
                                                    finish_reason=fin)])


def lignes(caplog) -> list[dict]:
    return [json.loads(r.getMessage()) for r in caplog.records if r.getMessage().startswith("{")]


def journaliser(caplog, releve, **kw) -> dict:
    with caplog.at_level(logging.INFO, logger="orientia.api.v2"):
        sv2._journal("rid", CID, time.perf_counter(), releve=releve, **kw)
    return lignes(caplog)[-1]


def ecarts(obtenu: list | None, attendu: list[dict]) -> list[str]:
    if obtenu is None:
        return ["champ appels absent"]
    e = [f"{len(obtenu)} entrées pour {len(attendu)} appels"] if len(obtenu) != len(attendu) else []
    return e + [f"appel {i} : {o} au lieu de {a}" for i, (o, a) in enumerate(zip(obtenu, attendu)) if o != a]


# ─────────────────────────── J1 : cerveau chez Scaleway ───────────────────────────


def _tour_scaleway(caplog):
    scw = SdkFaux(reponse("glm-5.3", 12_000, 10_000, 900, 700, cree=1_500, fin="tool_calls"),
                  reponse("glm-5.3", 15_000, 12_000, 2_000, 1_600, cree=2_800))
    mis = SdkFaux(reponse("mistral-small-2603", 800, 0, 10, None))
    c = client(scw, mis)
    c.chat.complete(model="mistral-small-2603", messages=MESSAGES)        # filtre
    c.chat.complete(**DEMANDE)
    c.embeddings.create(model="mistral-embed-2312", inputs=["q"])
    c.chat.complete(**DEMANDE)
    return journaliser(caplog, c.releve)


ATTENDU_SCALEWAY = [
    {"fournisseur": "scaleway", "secondes": 0.0, "entree": 12_000, "cache": 10_000, "sortie": 900, "raisonnement": 700,
     "fin": "tool_calls", "cache_cree": 1_500},
    {"fournisseur": "scaleway", "secondes": 0.0, "entree": 15_000, "cache": 12_000, "sortie": 2_000,
     "raisonnement": 1_600, "fin": "stop", "cache_cree": 2_800}]


def test_j1_une_entree_par_appel_au_cerveau_avec_son_cache(caplog):
    ligne = _tour_scaleway(caplog)
    assert ecarts(ligne["appels"], ATTENDU_SCALEWAY) == []
    # Le filtre et l'embedding restent dans `usage` par modèle, pas dans `appels`.
    assert set(ligne["usage"]) == {"glm-5.3", "mistral-small-2603", "mistral-embed-2312"}
    assert ligne["usage"]["glm-5.3"] == {"appels": 2, "entree": 27_000, "sortie": 2_900, "non_mesures": 0}
    # Forme d'avant gardée pour ses lecteurs.
    assert ligne["cerveau"] == [{"fournisseur": "scaleway", "secondes": 0.0}] * 2
    assert ligne["cout_usd"] is not None and ligne["cout_facture_usd"] is not None
    assert "question" not in json.dumps(ligne) and "R." not in json.dumps(ligne)


@pytest.mark.parametrize("levier", ["appel_sans_cache", "appel_non_journalise"])
def test_j1_falsification(caplog, monkeypatch, levier):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_CERVEAU", levier)
    assert ecarts(_tour_scaleway(caplog)["appels"], ATTENDU_SCALEWAY) != []


def test_bascule_vers_mistral_garde_l_echec_et_les_jetons_du_secours(caplog):
    c = client(SdkFaux(http(503)), SdkFaux(reponse(MODELE, 14_000, 9_000, 1_000, 800)))
    c.chat.complete(**DEMANDE)
    assert ecarts(journaliser(caplog, c.releve)["appels"], [
        {"fournisseur": "scaleway", "secondes": 0.0, "echec": "HTTP 503"},
        {"fournisseur": "mistral", "secondes": 0.0, "entree": 14_000, "cache": 9_000, "sortie": 1_000,
         "raisonnement": 800, "fin": "stop", "secours": True, "motif": "HTTP 503"}]) == []


def test_les_deux_en_echec_deux_entrees_sans_jetons(caplog):
    c = client(SdkFaux(http(503)), SdkFaux(http(502)))
    with pytest.raises(Exception):
        c.chat.complete(**DEMANDE)
    ligne = journaliser(caplog, c.releve, erreur="MODELE_EN_PANNE")
    assert ecarts(ligne["appels"], [{"fournisseur": "scaleway", "secondes": 0.0, "echec": "HTTP 503"},
                                    {"fournisseur": "mistral", "secondes": 0.0, "echec": "HTTP 502",
                                     "secours": True}]) == []
    assert ligne["cout_facture_usd"] is None          # aucun appel compté


def test_mistral_seul_les_appels_aboutis_du_releve(caplog):
    """Client d'avant (`ClientCompte`, garantie B4) : pas de `fournisseurs`, le détail vient du relevé."""
    c = ClientCompte(SdkFaux(reponse("mistral-small-2603", 800, 0, 10, None),
                             reponse(MODELE, 11_000, 8_000, 1_200, 900, fin="tool_calls")))
    c.chat.complete(model="mistral-small-2603", messages=MESSAGES)
    c.chat.complete(**{**DEMANDE, "model": MODELE})
    ligne = journaliser(caplog, c.releve)
    assert ligne["cerveau"] is None
    assert len(ligne["appels"]) == 1
    a = ligne["appels"][0]
    assert isinstance(a.pop("secondes"), float)       # horloge réelle ici
    assert a == {"fournisseur": "mistral", "entree": 11_000, "cache": 8_000, "sortie": 1_200, "raisonnement": 900,
                 "fin": "tool_calls"}


def test_un_releve_illisible_ne_coupe_pas_la_ligne(caplog):
    """Le journal suit la trame `done` : un défaut du détail laisse partir la ligne, sans `appels`, et se dit."""
    with caplog.at_level(logging.INFO, logger="orientia.api.v2"):
        sv2._journal("rid", CID, time.perf_counter(), usage={"glm-5.3": {"entree": 1, "sortie": 1}},
                     releve=SimpleNamespace())
    assert lignes(caplog)[-1]["appels"] is None and lignes(caplog)[-1]["usage"]
    assert any("détail des appels non journalisé" in r.getMessage() for r in caplog.records)


# ─────────────────────────── J2, J3 : coupure par ORIENTIA_TIMEOUT ───────────────────────────


class PipelineLent:
    """Un appel au cerveau, une attente au-delà du budget du flux, un second appel : le fil continue après la coupure."""

    def __init__(self, c, attente):
        self.c, self.attente = c, attente

    def repondre(self, message, etat, on_etape=None):
        self.c.chat.complete(**DEMANDE)
        time.sleep(self.attente)
        self.c.chat.complete(**DEMANDE)
        return {"reponse": "tard", "sources": [], "trace": {}}


def _tour_coupe(caplog, monkeypatch) -> list[dict]:
    scw = SdkFaux(reponse("glm-5.3", 12_000, 10_000, 900, 700), reponse("glm-5.3", 15_000, 12_000, 2_000, 1_600))
    c = client(scw, SdkFaux())
    service = sv2.ServiceV2(outils=object(), fabriquer=lambda: (c, PipelineLent(c, 0.6)), memoire=Memoire(),
                            empreinte={}, limite={"demande": None, "echeance_s": 0.1, "route_s": 0.2, "anomalie": None})

    async def jouer():
        tour = sv2.lancer(service, "q", CID, None)
        trames = [t async for t in sv2.flux(service, tour, CID, "rid")]
        await tour.tache
        for _ in range(3):
            await asyncio.sleep(0)                    # les rappels de fin de la tâche passent après son réveil
        return trames

    with caplog.at_level(logging.INFO, logger="orientia.api.v2"):
        trames = asyncio.run(jouer())
    assert b"ORIENTIA_TIMEOUT" in trames[-1]
    return [x for x in lignes(caplog) if "latence_s" in x]


def test_j2_la_coupure_journalise_ce_que_le_tour_a_consomme(caplog, monkeypatch):
    coupure = _tour_coupe(caplog, monkeypatch)[0]
    assert coupure["erreur"] == "ORIENTIA_TIMEOUT" and "evenement" not in coupure
    assert [a["entree"] for a in coupure["appels"] or []] == [12_000]
    assert (coupure["usage"] or {}).get("glm-5.3", {}).get("entree") == 12_000 and coupure["cout_usd"]


def test_j2_falsification_coupure_sans_releve(caplog, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", "coupure_sans_releve")
    coupure = _tour_coupe(caplog, monkeypatch)[0]
    assert coupure["appels"] is None and coupure["usage"] is None


def test_j3_le_fil_consomme_apres_la_coupure_et_sa_fin_est_journalisee(caplog, monkeypatch):
    journal = _tour_coupe(caplog, monkeypatch)
    assert len(journal) == 2
    fin = journal[1]
    assert fin["evenement"] == "fin_apres_le_flux" and fin["erreur"] is None
    # Le second appel est parti APRÈS la coupure : le fil ne s'annule pas (`asyncio.to_thread`).
    assert [a["entree"] for a in fin["appels"]] == [12_000, 15_000]
    assert fin["usage"]["glm-5.3"]["entree"] == 27_000


def test_j3_falsification_fin_non_journalisee(caplog, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", "fin_apres_flux_non_journalisee")
    assert len(_tour_coupe(caplog, monkeypatch)) == 1


@pytest.mark.parametrize("levier", ["appel_sans_cache", "appel_non_journalise"])
def test_levier_du_cerveau_vu_par_la_sante_et_le_canary(monkeypatch, levier):
    """Un levier `ORIENTIA_SABOTAGE_CERVEAU` posé se voit dans `/health` (bloc `cerveau.sabotage`) et fait rougir le
    canary (B5). Les leviers `ORIENTIA_SABOTAGE_PROD` ne sont pas montrés par `/health`, comme ceux d'avant ce lot."""
    from scripts.prod.canary_health import ATTENDU, ecarts_cerveau
    monkeypatch.setenv("ORIENTIA_SABOTAGE_CERVEAU", levier)
    sante = cerveau.sante({"demande": "scaleway", "actif": "scaleway", "anomalie": None})
    assert sante["sabotage"] == levier
    permis = json.loads(ATTENDU.read_text(encoding="utf-8"))["cerveaux_permis"]
    assert ecarts_cerveau(sante, permis) == [f"levier de test posé : ORIENTIA_SABOTAGE_CERVEAU={levier}"]
