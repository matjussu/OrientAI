"""Relance de Mistral une fois avant la bascule chez Scaleway (lot 2, ordre 2026-12-03-0027, `src/api/cerveau.py`).

Option 1 de `docs/fiabilite/lot2-secours/CONCEPTION.md`, derrière `ORIENTIA_CERVEAU_RELANCE` (éteint par défaut).
Garanties, chacune avec un test qui rougit quand on pose son levier (`ORIENTIA_SABOTAGE_CERVEAU`, règle 9) :
- R1 : interrupteur allumé, un Mistral muet ou lent repart une fois chez Mistral ; s'il répond, Scaleway n'est pas
  appelé et le tour ne colle pas (levier `relance_absente`) ;
- R2 : une relance qui échoue bascule chez Scaleway et pose le collant, comme avant ; une seule relance par appel
  (levier `relance_sans_borne`) ;
- R3 : une panne franche (refus HTTP, réseau) bascule tout de suite, sans relance ; un dépassement de temps ne relance
  ni ne bascule (P1). Structurelle : la relance n'est tentée que sur `collante(e)`, vérifiée ici par les deux familles ;
- R4 : le délai que le pipeline donne à l'appel (210 s au plus en prod) borne la somme premier essai + relance +
  secours. Structurelle (le délai restant est recalculé à chaque essai), vérifiée par l'horloge simulée ;
- R5 : éteint (absent ou `0`), le code d'avant : mêmes appels, même relevé, même `/health`, même ligne de journal.
  Structurelle (une branche de code), vérifiée par comparaison au comportement d'avant et au `/health` réel de prod ;
- R6 : le journal du tour porte une entrée `relance` par relance (perdu, secondes, issue), de quoi mesurer le gain réel.
Aucun appel d'API.
"""
from __future__ import annotations

import json
import logging

import httpx
import pytest

from scripts.prod.canary_health import ATTENDU, ecarts_cerveau
from src.api import cerveau
from src.api import v2 as sv2
from src.api.flux_mistral import FournisseurLent
from src.api.flux_scaleway import FournisseurMuet
from src.v2.pipeline import MODELE, EtatConversation, Pipeline
from tests.api.test_cerveau import MESSAGES, OutilsLot, SdkFaux, http, reponse, serveurs  # noqa: F401 (fixture)
from tests.test_v2 import FiltreFaux, OutilsFaux

DELAI_MS = 210_000
DEMANDE = {"model": MODELE, "messages": MESSAGES, "temperature": 0.3, "tools": [{"t": 1}], "tool_choice": "auto",
           "timeout_ms": DELAI_MS}


@pytest.fixture(autouse=True)
def propre(monkeypatch):
    for k in ("ORIENTIA_CERVEAU", "ORIENTIA_CERVEAU_SECOURS", "SCALEWAY_API_KEY", "ORIENTIA_SABOTAGE_CERVEAU",
              "ORIENTIA_CERVEAU_RELANCE"):
        monkeypatch.delenv(k, raising=False)
    from src.eval.multiversion import comptage
    monkeypatch.setattr(comptage, "REFUS", comptage.RegistreRefus())


class Horloge:
    def __init__(self):
        self.t = 0.0

    def __call__(self):
        return self.t


class SdkTemps(SdkFaux):
    """Fournisseur dont chaque issue prend un temps : `(secondes, réponse ou erreur)`, l'horloge avance d'autant."""

    def __init__(self, horloge: Horloge, *issues):
        super().__init__(*[i for _, i in issues])
        self.h, self.durees = horloge, [d for d, _ in issues]

    def complete(self, **kw):
        self.h.t += self.durees.pop(0)
        return super().complete(**kw)


def muet():
    return FournisseurMuet("Mistral muet depuis 15 s")


def lent():
    return FournisseurLent("Mistral sous le débit minimal")


def client(mistral_issues, scaleway_issues, relances=1):
    h = Horloge()
    mis, scw = SdkTemps(h, *mistral_issues), SdkTemps(h, *scaleway_issues)
    c = cerveau.ClientCerveau(mis, scw, horloge=h, principal="mistral", relances=relances)
    return c, mis, scw, h


def levier(monkeypatch, nom):
    if nom:
        monkeypatch.setenv("ORIENTIA_SABOTAGE_CERVEAU", nom)


# ─────────────────────────── R1 : la relance qui repart ───────────────────────────

@pytest.mark.parametrize("panne", [muet, lent])
@pytest.mark.parametrize("sabotage", [None, "relance_absente"])
def test_r1_relance_qui_repart_n_appelle_pas_scaleway(monkeypatch, panne, sabotage):
    levier(monkeypatch, sabotage)
    c, mis, scw, h = client([(15.0, panne()), (12.0, reponse(MODELE, sortie=900))],
                            [(30.0, reponse("glm-5.3"))])
    r = c.chat.complete(**DEMANDE)
    if sabotage:                       # le levier rend le code d'avant : bascule et collant
        assert len(mis.recus) == 1 and len(scw.recus) == 1 and c.collant == type(panne()).__name__
        return
    assert r.model == MODELE and len(mis.recus) == 2 and scw.recus == [] and c.collant is None
    assert mis.recus[0] == DEMANDE                                     # premier essai : la demande d'avant
    assert mis.recus[1] == {**DEMANDE, "timeout_ms": DELAI_MS - 15_000}  # relance : ce qui reste du délai
    premier, relance = c.releve.fournisseurs
    assert premier == {"fournisseur": "mistral", "secondes": 15.0, "echec": type(panne()).__name__}
    assert relance["fournisseur"] == "mistral" and relance["relance"] is True and relance["secondes"] == 12.0
    assert relance["sortie"] == 900 and "echec" not in relance


def test_r1_une_relance_par_appel_pas_par_tour():
    """Deux appels du même tour, muets chacun une fois : chacun a sa relance, et aucun ne va chez Scaleway."""
    c, mis, scw, _ = client([(15.0, muet()), (5.0, reponse(MODELE)), (15.0, muet()), (5.0, reponse(MODELE))], [])
    c.chat.complete(**DEMANDE)
    c.chat.complete(**DEMANDE)
    assert len(mis.recus) == 4 and scw.recus == [] and c.collant is None
    assert [x.get("relance", False) for x in c.releve.fournisseurs] == [False, True, False, True]


# ─────────────────────────── R2 : la relance qui échoue, puis bascule ───────────────────────────

@pytest.mark.parametrize("sabotage", [None, "relance_sans_borne"])
def test_r2_relance_qui_echoue_bascule_et_colle(monkeypatch, sabotage):
    levier(monkeypatch, sabotage)
    c, mis, scw, h = client([(15.0, muet()), (15.0, muet()), (5.0, reponse(MODELE))],
                            [(20.0, reponse("glm-5.3")), (10.0, reponse("glm-5.3"))])
    r = c.chat.complete(**DEMANDE)
    if sabotage:                       # sans borne : une deuxième relance, Mistral finit par répondre
        assert len(mis.recus) == 3 and scw.recus == []
        return
    assert len(mis.recus) == 2 and len(scw.recus) == 1 and r.model == MODELE   # présenté sous le nom demandé
    assert scw.recus[0]["timeout_ms"] == DELAI_MS - 30_000 and scw.recus[0]["model"] == "glm-5.3"
    assert c.collant == "FournisseurMuet"
    premier, relance, secours = c.releve.fournisseurs
    assert premier["echec"] == relance["echec"] == "FournisseurMuet" and relance["relance"] is True
    assert secours["fournisseur"] == "scaleway" and secours["secours"] is True and secours["motif"] == "FournisseurMuet"
    # Appel suivant du même tour : collant, directement chez Scaleway, sans nouvelle relance (règle de B685 gardée).
    c.chat.complete(**DEMANDE)
    assert len(mis.recus) == 2 and len(scw.recus) == 2
    assert c.releve.fournisseurs[-1]["motif"] == "collant : FournisseurMuet"


def test_r2_relance_refusee_en_503_bascule_sans_coller():
    """Une relance refusée en 503 : panne franche, bascule appel par appel (le collant reste réservé au muet et au lent)."""
    c, mis, scw, _ = client([(15.0, muet()), (0.5, http(503))], [(20.0, reponse("glm-5.3"))])
    c.chat.complete(**DEMANDE)
    assert len(mis.recus) == 2 and len(scw.recus) == 1 and c.collant is None
    assert c.releve.fournisseurs[1] == {"fournisseur": "mistral", "secondes": 0.5, "echec": "HTTP 503", "relance": True}


# ─────────────────────────── R3 : pas de relance inutile ───────────────────────────

@pytest.mark.parametrize("erreur", [http(503), http(429), http(401), httpx.ConnectError("refus"),
                                    httpx.RemoteProtocolError("coupé")])
def test_r3_panne_franche_bascule_tout_de_suite(erreur):
    c, mis, scw, _ = client([(0.3, erreur)], [(20.0, reponse("glm-5.3"))])
    c.chat.complete(**DEMANDE)
    assert len(mis.recus) == 1 and len(scw.recus) == 1 and c.collant is None
    assert not any(x.get("relance") for x in c.releve.fournisseurs)


def test_r3_depassement_ni_relance_ni_bascule():
    c, mis, scw, _ = client([(210.0, httpx.ReadTimeout("délai"))], [])
    with pytest.raises(httpx.ReadTimeout):
        c.chat.complete(**DEMANDE)
    assert len(mis.recus) == 1 and scw.recus == []


def test_r3_relance_en_depassement_remonte_sans_bascule():
    """La relance elle-même écrit jusqu'au bout de son délai : un dépassement, qui ne bascule pas (P1)."""
    c, mis, scw, _ = client([(15.0, muet()), (195.0, httpx.ReadTimeout("délai"))], [])
    with pytest.raises(httpx.ReadTimeout):
        c.chat.complete(**DEMANDE)
    assert len(mis.recus) == 2 and scw.recus == []


def test_r3_erreur_de_demande_ne_relance_pas():
    c, mis, scw, _ = client([(0.3, http(400))], [])
    with pytest.raises(Exception):
        c.chat.complete(**DEMANDE)
    assert len(mis.recus) == 1 and scw.recus == []


# ─────────────────────────── R4 : la limite du tour ───────────────────────────

def test_r4_premier_essai_relance_et_secours_tiennent_dans_le_delai():
    """Chaque appel reçoit au plus ce qui reste : le temps passé plus le délai donné ne dépasse jamais 210 s."""
    c, mis, scw, h = client([(40.0, lent()), (15.0, muet())], [(30.0, reponse("glm-5.3"))])
    c.chat.complete(**DEMANDE)
    assert mis.recus[1]["timeout_ms"] == DELAI_MS - 40_000
    assert scw.recus[0]["timeout_ms"] == DELAI_MS - 55_000
    assert h.t == 85.0


def test_r4_plus_de_temps_pas_de_relance():
    """Le premier essai a mangé tout le délai : ni relance ni secours, l'erreur remonte au pipeline (échéance)."""
    c, mis, scw, _ = client([(30.0, muet())], [])
    with pytest.raises(FournisseurMuet):
        c.chat.complete(**{**DEMANDE, "timeout_ms": 30_000})
    assert len(mis.recus) == 1 and scw.recus == []


def test_r4_relance_qui_mange_le_reste_ne_lance_pas_le_secours():
    c, mis, scw, _ = client([(15.0, muet()), (15.0, muet())], [])
    with pytest.raises(FournisseurMuet):
        c.chat.complete(**{**DEMANDE, "timeout_ms": 30_000})
    assert len(mis.recus) == 2 and mis.recus[1]["timeout_ms"] == 15_000 and scw.recus == []


def test_r4_pipeline_a_210_s_ne_depasse_pas_l_echeance():
    """Bout en bout : échéance de 210 s, Mistral muet 15 s puis la relance répond. Le pipeline voit un seul appel."""
    h = Horloge()
    mis = SdkTemps(h, (15.0, muet()), (20.0, reponse(MODELE, "Je n'ai pas encore lu de fiche.")))
    scw = SdkTemps(h)
    c = cerveau.ClientCerveau(mis, scw, horloge=h, principal="mistral", relances=1)
    p = Pipeline(c, outils=OutilsFaux(), classifieur=FiltreFaux(), sommeil=lambda s: None, modele=MODELE,
                 echeance_s=210, horloge=h)
    r = p.repondre("question", EtatConversation())
    assert r["reponse"] == "Je n'ai pas encore lu de fiche." and scw.recus == []
    assert mis.recus[0]["timeout_ms"] <= 210_000 and mis.recus[1]["timeout_ms"] == mis.recus[0]["timeout_ms"] - 15_000
    assert len(r["trace"]["appels_modele"]) == 1 and r["trace"]["appels_modele"][0]["modele_rendu"] == MODELE


# ─────────────────────────── R5 : éteint, le code d'avant ───────────────────────────

@pytest.mark.parametrize("valeur", [None, "0"])
def test_r5_eteint_meme_bascule_que_avant(monkeypatch, valeur):
    if valeur is not None:
        monkeypatch.setenv("ORIENTIA_CERVEAU_RELANCE", valeur)
    assert cerveau.relance() == {"relances": 0, "anomalie": None}
    c, mis, scw, _ = client([(15.0, muet())], [(20.0, reponse("glm-5.3"))], relances=cerveau.relance()["relances"])
    c.chat.complete(**DEMANDE)
    assert len(mis.recus) == 1 and scw.recus[0]["timeout_ms"] == DELAI_MS - 15_000 and c.collant == "FournisseurMuet"
    assert [set(x) for x in c.releve.fournisseurs] == [
        {"fournisseur", "secondes", "echec"},
        {"fournisseur", "secondes", "entree", "cache", "sortie", "raisonnement", "fin", "secours", "motif"}]


def test_r5_par_defaut_le_client_ne_relance_pas():
    assert cerveau.ClientCerveau(SdkFaux(), SdkFaux(), principal="mistral").relances == 0


def test_r5_sous_scaleway_principal_la_relance_est_sans_effet():
    assert cerveau.ClientCerveau(SdkFaux(), SdkFaux(), principal="scaleway", relances=1).relances == 0


def _sante_prod():
    return cerveau.sante({"demande": "mistral", "actif": "mistral", "secours": "scaleway", "anomalie": None})


def test_r5_sante_eteinte_identique_a_la_prod_et_allumee_le_dit(monkeypatch):
    """Éteint : le bloc `cerveau` a exactement les clés du `/health` réel de prod du 28/11. Allumé : `relance` en plus,
    et le canary reste vert. Une valeur inconnue n'allume rien et rougit le canary."""
    prod = json.loads((ATTENDU.parents[2] / "tests/fixtures/health_prod_v2_2026-11-28.json").read_text(
        encoding="utf-8"))["v2"]["cerveau"]
    eteint = _sante_prod()
    assert list(eteint) == list(prod) and "relance" not in eteint
    permis = json.loads(ATTENDU.read_text(encoding="utf-8"))["cerveaux_permis"]
    monkeypatch.setenv("ORIENTIA_CERVEAU_RELANCE", "1")
    allume = _sante_prod()
    assert allume["relance"] == 1 and {k: v for k, v in allume.items() if k != "relance"} == eteint
    assert ecarts_cerveau(allume, permis, exige_secours=True) == []
    # Sans secours, la relance n'agit pas : la clé n'apparaît pas.
    assert "relance" not in cerveau.sante({"demande": "mistral", "actif": "mistral", "secours": None, "anomalie": None})
    monkeypatch.setenv("ORIENTIA_CERVEAU_RELANCE", "oui")
    assert cerveau.relance()["relances"] == 0
    inconnu = _sante_prod()
    assert "relance" not in inconnu and "ORIENTIA_CERVEAU_RELANCE" in inconnu["anomalie"]
    assert ecarts_cerveau(inconnu, permis, exige_secours=True)


@pytest.mark.parametrize("valeur, attendu", [(None, 0), ("0", 0), ("1", 1), ("2", 0)])
def test_r5_fabrique_passe_l_interrupteur_au_client(serveurs, monkeypatch, valeur, attendu):  # noqa: F811
    monkeypatch.setenv("ORIENTIA_CERVEAU_SECOURS", "scaleway")
    monkeypatch.setenv("SCALEWAY_API_KEY", "cle-factice")
    if valeur is not None:
        monkeypatch.setenv("ORIENTIA_CERVEAU_RELANCE", valeur)
    c, _ = sv2.fabrique_mistral(OutilsLot())()
    assert type(c) is cerveau.ClientCerveau and c.relances == attendu


# ─────────────────────────── R6 : le journal du tour ───────────────────────────

def test_r6_journal_une_entree_par_relance_et_rien_sans_relance(caplog):
    repartie = [{"fournisseur": "mistral", "secondes": 15.2, "echec": "FournisseurMuet"},
                {"fournisseur": "mistral", "secondes": 21.0, "relance": True}]
    ratee = [{"fournisseur": "mistral", "secondes": 38.0, "echec": "FournisseurLent"},
             {"fournisseur": "mistral", "secondes": 15.0, "echec": "FournisseurMuet", "relance": True},
             {"fournisseur": "scaleway", "secondes": 80.0, "secours": True, "motif": "FournisseurMuet"}]
    sans = [{"fournisseur": "mistral", "secondes": 15.0, "echec": "FournisseurMuet"},
            {"fournisseur": "scaleway", "secondes": 80.0, "secours": True, "motif": "FournisseurMuet"}]
    with caplog.at_level(logging.INFO, logger="orientia.api.v2"):
        for f in (repartie, ratee, sans):
            sv2._journal("rid", "conversation-1", 0.0, r={"trace": {}, "fournisseurs_cerveau": f}, usage={})
    l1, l2, l3 = (json.loads(r.getMessage()) for r in caplog.records)
    assert l1["relance"] == [{"perdu_s": 15.2, "motif": "FournisseurMuet", "secondes": 21.0, "issue": "repartie"}]
    assert l2["relance"] == [{"perdu_s": 38.0, "motif": "FournisseurLent", "secondes": 15.0,
                              "issue": "FournisseurMuet"}]
    assert l1["cerveau"][1]["relance"] is True
    assert "relance" not in l3 and l3["cerveau"] == sans                      # éteint : la ligne d'avant


def test_r6_le_relevé_d_un_vrai_client_donne_la_ligne(caplog):
    c, *_ = client([(15.0, muet()), (12.0, reponse(MODELE))], [])
    c.chat.complete(**DEMANDE)
    assert sv2.relances_du_tour(c.releve.fournisseurs) == [
        {"perdu_s": 15.0, "motif": "FournisseurMuet", "secondes": 12.0, "issue": "repartie"}]


# ─────────────────────────── Par le vrai transport en flux de Mistral (B685) ───────────────────────────

@pytest.mark.parametrize("sabotage", [None, "relance_absente"])
def test_flux_reel_lent_puis_relance_rapide(monkeypatch, sabotage):
    """Le transport de B685 juge le premier appel lent (8,7 jetons par seconde, le tour du 24/11) ; la relance passe
    par le même transport, sur le corps réel de la sonde, et porte sa propre mesure de flux."""
    from tests.api.test_flux_mistral import SONDE, Faux, HorlogeFlux, flux_cadence, sdk_mistral
    from src.api.flux_mistral import TransportFluxMistral
    levier(monkeypatch, sabotage)
    h = HorlogeFlux()
    t = TransportFluxMistral(Faux(flux_cadence(h, 8.7, 171.0), (SONDE / "texte_flux.sse").read_bytes()), horloge=h)
    scw = SdkFaux(reponse("glm-5.3"))
    c = cerveau.ClientCerveau(sdk_mistral(t), scw, horloge=h, principal="mistral", flux_mistral=t, relances=1)
    c.chat.complete(model=MODELE, messages=MESSAGES, timeout_ms=DELAI_MS)
    if sabotage:
        assert len(t._interne.recues) == 1 and len(scw.recus) == 1
        return
    assert len(t._interne.recues) == 2 and scw.recus == [] and c.collant is None
    lent_, relance = c.releve.fournisseurs
    assert lent_["echec"] == "FournisseurLent" and relance["relance"] is True and "echec" not in relance
    # Chaque essai porte sa mesure de flux (remise à zéro entre les deux) : le lent a sa fenêtre sous le seuil, la
    # relance n'hérite pas de la sienne.
    assert lent_["premier_octet_s"] == 0.5 and "fenetre_min_car" in lent_
    assert "premier_octet_s" in relance and relance.get("fenetre_min_car") != lent_["fenetre_min_car"]
