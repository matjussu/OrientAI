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

Correction du 03/12 (ordre 2026-12-03-1045, après le premier cas réel : lent relancé, relance lente, 5,5 s laissées à
Scaleway) :
- C1 : seul un silence relance ; une lenteur bascule tout de suite (levier `relance_sur_lenteur`) ;
- C2 : la relance n'a lieu que si, la réserve du secours et la marge du transport mises de côté, il lui reste au moins
  15 s ; son délai est ce budget, et coupée par lui elle bascule : le secours garde au moins la réserve, quelle que
  soit la façon dont la relance rate (levier `reserve_ignoree`) ;
- C3 : le cas du 03/12 rejoué, chiffres du journal : aucune relance, 89,1 s au secours ; le levier `relance_d_avant`
  (règle de #384) rend exactement les 5,46 s du 03/12.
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
from src.api.flux_scaleway import SILENCE_S, FournisseurMuet
from src.v2.pipeline import MODELE, EtatConversation, Pipeline
from tests.api.test_cerveau import MESSAGES, OutilsLot, SdkFaux, http, reponse, serveurs  # noqa: F401 (fixture)
from tests.test_v2 import FiltreFaux, OutilsFaux

DELAI_MS = 210_000
# Ce que la relance garde de côté : la réserve du secours et la marge du transport (`relance_permise`).
MIS_DE_COTE_MS = int((cerveau.RESERVE_SECOURS_S + SILENCE_S) * 1000)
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

@pytest.mark.parametrize("sabotage", [None, "relance_absente"])
def test_r1_relance_qui_repart_n_appelle_pas_scaleway(monkeypatch, sabotage):
    levier(monkeypatch, sabotage)
    c, mis, scw, h = client([(15.0, muet()), (12.0, reponse(MODELE, sortie=900))],
                            [(30.0, reponse("glm-5.3"))])
    r = c.chat.complete(**DEMANDE)
    if sabotage:                       # le levier rend le code d'avant : bascule et collant
        assert len(mis.recus) == 1 and len(scw.recus) == 1 and c.collant == "FournisseurMuet"
        return
    assert r.model == MODELE and len(mis.recus) == 2 and scw.recus == [] and c.collant is None
    assert mis.recus[0] == DEMANDE                                     # premier essai : la demande d'avant
    # Relance : ce qui reste du délai, moins la réserve du secours et la marge du transport (C2).
    assert mis.recus[1] == {**DEMANDE, "timeout_ms": DELAI_MS - 15_000 - MIS_DE_COTE_MS}
    premier, relance = c.releve.fournisseurs
    assert premier == {"fournisseur": "mistral", "secondes": 15.0, "echec": "FournisseurMuet"}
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


def test_r3_relance_en_depassement_remonte_sans_bascule_sous_la_regle_d_avant(monkeypatch):
    """Règle de #384 (levier `reserve_ignoree`) : la relance reçoit tout le reste et écrit jusqu'au bout, un
    dépassement de l'échéance du tour, qui ne bascule pas (P1). Sous la règle corrigée, voir
    `test_c2_relance_coupee_par_son_plafond_bascule_avec_la_reserve`."""
    levier(monkeypatch, "reserve_ignoree")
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
    c, mis, scw, h = client([(40.0, muet()), (15.0, muet())], [(30.0, reponse("glm-5.3"))])
    c.chat.complete(**DEMANDE)
    assert mis.recus[1]["timeout_ms"] == DELAI_MS - 40_000 - MIS_DE_COTE_MS
    assert scw.recus[0]["timeout_ms"] == DELAI_MS - 55_000
    assert h.t == 85.0


def test_r4_plus_de_temps_pas_de_relance():
    """Le premier essai a mangé tout le délai : ni relance ni secours, l'erreur remonte au pipeline (échéance)."""
    c, mis, scw, _ = client([(30.0, muet())], [])
    with pytest.raises(FournisseurMuet):
        c.chat.complete(**{**DEMANDE, "timeout_ms": 30_000})
    assert len(mis.recus) == 1 and scw.recus == []


@pytest.mark.parametrize("sabotage", [None, "reserve_ignoree"])
def test_r4_relance_qui_mangerait_le_reste_n_a_pas_lieu(monkeypatch, sabotage):
    """30 s de délai, muet 15 s : la relance prendrait tout ce qui reste. Règle corrigée : pas de relance, le secours
    reçoit les 15 s. Sous le levier (règle de #384), la relance les mange et le secours n'est jamais appelé."""
    levier(monkeypatch, sabotage)
    c, mis, scw, _ = client([(15.0, muet()), (15.0, muet())], [(10.0, reponse("glm-5.3"))])
    if sabotage:
        with pytest.raises(FournisseurMuet):
            c.chat.complete(**{**DEMANDE, "timeout_ms": 30_000})
        assert len(mis.recus) == 2 and mis.recus[1]["timeout_ms"] == 15_000 and scw.recus == []
        return
    c.chat.complete(**{**DEMANDE, "timeout_ms": 30_000})
    assert len(mis.recus) == 1 and scw.recus[0]["timeout_ms"] == 15_000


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
    assert mis.recus[0]["timeout_ms"] <= 210_000
    assert mis.recus[1]["timeout_ms"] == mis.recus[0]["timeout_ms"] - 15_000 - MIS_DE_COTE_MS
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
    assert allume["relance"] == 1 and allume["relance_reserve_s"] == cerveau.RESERVE_SECOURS_S
    assert {k: v for k, v in allume.items() if k not in ("relance", "relance_reserve_s")} == eteint
    assert ecarts_cerveau(allume, permis, exige_secours=True) == []
    # Sans secours, la relance n'agit pas : les clés n'apparaissent pas.
    assert "relance" not in cerveau.sante({"demande": "mistral", "actif": "mistral", "secours": None, "anomalie": None})
    monkeypatch.setenv("ORIENTIA_CERVEAU_RELANCE", "oui")
    assert cerveau.relance()["relances"] == 0
    inconnu = _sante_prod()
    assert "relance" not in inconnu and "relance_reserve_s" not in inconnu
    assert "ORIENTIA_CERVEAU_RELANCE" in inconnu["anomalie"]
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

@pytest.mark.parametrize("sabotage", [None, "relance_sur_lenteur"])
def test_flux_reel_lent_ne_relance_pas(monkeypatch, sabotage):
    """C1 par le vrai transport de B685 : un appel jugé lent (8,7 jetons par seconde, le tour du 24/11) bascule tout de
    suite chez Scaleway, sans relance. Sous le levier, il est relancé, sur le corps réel de la sonde (le défaut du 03/12
    revient), et la relance porte sa propre mesure de flux."""
    from tests.api.test_flux_mistral import SONDE, Faux, HorlogeFlux, flux_cadence, sdk_mistral
    from src.api.flux_mistral import TransportFluxMistral
    levier(monkeypatch, sabotage)
    h = HorlogeFlux()
    t = TransportFluxMistral(Faux(flux_cadence(h, 8.7, 171.0), (SONDE / "texte_flux.sse").read_bytes()), horloge=h)
    scw = SdkFaux(reponse("glm-5.3"))
    c = cerveau.ClientCerveau(sdk_mistral(t), scw, horloge=h, principal="mistral", flux_mistral=t, relances=1)
    c.chat.complete(model=MODELE, messages=MESSAGES, timeout_ms=DELAI_MS)
    if sabotage:
        assert len(t._interne.recues) == 2 and scw.recus == [] and c.collant is None
        lent_, relance = c.releve.fournisseurs
        assert lent_["echec"] == "FournisseurLent" and relance["relance"] is True and "echec" not in relance
        assert "premier_octet_s" in relance and relance.get("fenetre_min_car") != lent_["fenetre_min_car"]
        return
    assert len(t._interne.recues) == 1 and len(scw.recus) == 1 and c.collant == "FournisseurLent"
    lent_, secours = c.releve.fournisseurs
    assert lent_["echec"] == "FournisseurLent" and lent_["premier_octet_s"] == 0.5 and "fenetre_min_car" in lent_
    assert secours["secours"] is True and not any(x.get("relance") for x in c.releve.fournisseurs)


# ─────────────────────────── C1 : seul un silence relance ───────────────────────────

@pytest.mark.parametrize("sabotage", [None, "relance_sur_lenteur"])
def test_c1_lent_ne_relance_pas_meme_avec_tout_le_temps(monkeypatch, sabotage):
    """Lent au bout de 20 s, 190 s devant soi : bascule tout de suite, collant posé, comme interrupteur éteint."""
    levier(monkeypatch, sabotage)
    c, mis, scw, _ = client([(20.0, lent()), (10.0, reponse(MODELE))], [(30.0, reponse("glm-5.3"))])
    c.chat.complete(**DEMANDE)
    if sabotage:
        assert len(mis.recus) == 2 and scw.recus == []
        return
    assert len(mis.recus) == 1 and len(scw.recus) == 1 and c.collant == "FournisseurLent"
    assert scw.recus[0]["timeout_ms"] == DELAI_MS - 20_000


def test_c1_muet_une_seule_relance():
    """Muet, relance muette : une relance, puis la bascule (le muet relance, une fois)."""
    c, mis, scw, _ = client([(15.0, muet()), (15.0, muet())], [(30.0, reponse("glm-5.3"))])
    c.chat.complete(**DEMANDE)
    assert len(mis.recus) == 2 and len(scw.recus) == 1 and c.collant == "FournisseurMuet"


# ─────────────────────────── C2 : la réserve du secours ───────────────────────────

SEUIL_MS = MIS_DE_COTE_MS + int(SILENCE_S * 1000)     # 119 s : réserve 89 + marge 15 + jugement d'un silence 15


@pytest.mark.parametrize("reste_ms, relancee", [(SEUIL_MS, True), (SEUIL_MS - 1, False)])
def test_c2_seuil_de_la_relance(reste_ms, relancee):
    """Le seuil, à la milliseconde : 119 s restants après le silence, relance de 15 s ; une de moins, aucune."""
    c, mis, scw, _ = client([(15.0, muet()), (5.0, reponse(MODELE))], [(30.0, reponse("glm-5.3"))])
    c.chat.complete(**{**DEMANDE, "timeout_ms": reste_ms + 15_000})
    if relancee:
        assert len(mis.recus) == 2 and mis.recus[1]["timeout_ms"] == int(SILENCE_S * 1000) and scw.recus == []
    else:
        assert len(mis.recus) == 1 and scw.recus[0]["timeout_ms"] == reste_ms


@pytest.mark.parametrize("sabotage", [None, "reserve_ignoree"])
def test_c2_reserve_insuffisante_pas_de_relance(monkeypatch, sabotage):
    """Muet après 100 s de tour (110 s restants, sous le seuil de 119) : pas de relance, Scaleway reçoit les 110 s."""
    levier(monkeypatch, sabotage)
    c, mis, scw, _ = client([(15.0, muet()), (5.0, reponse(MODELE))], [(30.0, reponse("glm-5.3"))])
    c.chat.complete(**{**DEMANDE, "timeout_ms": 125_000})
    if sabotage:
        assert len(mis.recus) == 2 and scw.recus == []
        return
    assert len(mis.recus) == 1 and scw.recus[0]["timeout_ms"] == 110_000


@pytest.mark.parametrize("sabotage", [None, "reserve_ignoree"])
def test_c2_relance_lente_et_tardive_laisse_la_reserve(monkeypatch, sabotage):
    """Le défaut du 03/12 après un MUET : la relance part, puis se révèle lente au bout de son délai entier. Le secours
    garde au moins la réserve. Sous le levier, elle reçoit tout le reste et le secours n'a plus que 5 s."""
    levier(monkeypatch, sabotage)
    plafond_s = (DELAI_MS - 15_000 - MIS_DE_COTE_MS) / 1000
    duree_relance = 190.0 if sabotage else plafond_s
    c, mis, scw, _ = client([(15.0, muet()), (duree_relance, lent())], [(30.0, reponse("glm-5.3"))])
    c.chat.complete(**DEMANDE)
    assert len(mis.recus) == 2 and len(scw.recus) == 1
    if sabotage:
        assert scw.recus[0]["timeout_ms"] == 5_000
        return
    assert scw.recus[0]["timeout_ms"] == MIS_DE_COTE_MS >= cerveau.RESERVE_SECOURS_S * 1000
    assert c.collant == "FournisseurLent"


@pytest.mark.parametrize("sabotage", [None, "reserve_ignoree"])
def test_c2_relance_coupee_par_son_plafond_bascule_avec_la_reserve(monkeypatch, sabotage):
    """La relance écrit jusqu'au bout du délai qu'on lui a donné : c'est notre plafond, pas l'échéance du tour. Elle
    bascule, le collant est posé, et Scaleway reçoit au moins la réserve. Sous le levier (plus de plafond), le même
    dépassement va jusqu'à l'échéance et remonte sans bascule (P1)."""
    levier(monkeypatch, sabotage)
    plafond_s = (DELAI_MS - 15_000 - MIS_DE_COTE_MS) / 1000
    c, mis, scw, _ = client([(15.0, muet()), (195.0 if sabotage else plafond_s, httpx.ReadTimeout("délai"))],
                            [(30.0, reponse("glm-5.3"))])
    if sabotage:
        with pytest.raises(httpx.ReadTimeout):
            c.chat.complete(**DEMANDE)
        assert scw.recus == []
        return
    c.chat.complete(**DEMANDE)
    assert len(mis.recus) == 2 and len(scw.recus) == 1 and c.collant == "ReadTimeout"
    assert scw.recus[0]["timeout_ms"] >= cerveau.RESERVE_SECOURS_S * 1000
    relance = c.releve.fournisseurs[1]
    assert relance["relance"] is True and relance["echec"] == "ReadTimeout"
    assert c.releve.fournisseurs[2]["motif"] == "ReadTimeout"


def test_c2_depassement_du_premier_essai_reste_p1():
    """Seule la relance a un plafond à elle : le premier essai en dépassement ne bascule toujours pas (P1)."""
    c, mis, scw, _ = client([(210.0, httpx.ReadTimeout("délai"))], [])
    with pytest.raises(httpx.ReadTimeout):
        c.chat.complete(**DEMANDE)
    assert len(mis.recus) == 1 and scw.recus == []


def test_plafond_flux_reel_depasse_de_moins_d_un_silence():
    """La marge du transport, mesurée sur le vrai transport de B685 : un flux rapide qui se tait juste avant son délai
    et reprend 14,9 s plus tard n'est coupé qu'à la reprise, après son délai, de moins de `SILENCE_S`. C'est pourquoi
    la relance garde `SILENCE_S` de plus que la réserve."""
    from tests.api.test_flux_mistral import Faux, HorlogeFlux, morceau_mistral, sdk_mistral
    from src.api.flux_mistral import TransportFluxMistral
    h = HorlogeFlux()

    def gen():
        while h.t < 59.5:
            h.t += 0.5
            yield f"data: {json.dumps(morceau_mistral(pense='a' * 370))}\n\n".encode()
        h.t += 14.9
        yield f"data: {json.dumps(morceau_mistral(pense='a' * 370))}\n\n".encode()
    t = TransportFluxMistral(Faux(gen()), horloge=h)
    with pytest.raises(httpx.ReadTimeout):
        sdk_mistral(t, timeout_ms=60_000).chat.complete(model=MODELE, messages=MESSAGES)
    assert 60.0 < h.t < 60.0 + SILENCE_S


@pytest.mark.parametrize("sabotage", [None, "reserve_ignoree"])
def test_c2_flux_reel_relance_coupee_tard_laisse_la_reserve(monkeypatch, sabotage):
    """Bout en bout par le vrai transport : premier appel muet ; la relance écrit vite jusqu'à 1 s de son délai, se tait
    14,9 s, reprend. Le transport ne la coupe qu'à la reprise, après son délai ; Scaleway garde quand même la réserve.
    Sous le levier, la même relance a tout le reste du délai et le secours n'est jamais appelé."""
    from tests.api.test_flux_mistral import Faux, HorlogeFlux, morceau_mistral, sdk_mistral
    from src.api.flux_mistral import TransportFluxMistral
    levier(monkeypatch, sabotage)
    h = HorlogeFlux()

    def muet_():
        h.t += 15.0
        raise httpx.ReadTimeout("aucun octet")
        yield b""

    plafond = (195.0 if sabotage else (DELAI_MS - 15_000 - MIS_DE_COTE_MS) / 1000)

    def relance_():
        debut = h.t
        while h.t - debut < plafond - 1.0:
            h.t += 0.5
            yield f"data: {json.dumps(morceau_mistral(pense='a' * 370))}\n\n".encode()
        h.t += 14.9
        yield f"data: {json.dumps(morceau_mistral(pense='a' * 370))}\n\n".encode()
    t = TransportFluxMistral(Faux(muet_(), relance_()), horloge=h)
    scw = SdkFaux(reponse("glm-5.3"))
    c = cerveau.ClientCerveau(sdk_mistral(t), scw, horloge=h, principal="mistral", flux_mistral=t, relances=1)
    if sabotage:
        with pytest.raises(httpx.ReadTimeout):
            c.chat.complete(model=MODELE, messages=MESSAGES, timeout_ms=DELAI_MS)
        assert scw.recus == []
        return
    c.chat.complete(model=MODELE, messages=MESSAGES, timeout_ms=DELAI_MS)
    premier, relance, secours = c.releve.fournisseurs
    assert premier["echec"] == "FournisseurMuet" and relance["relance"] is True and relance["echec"] == "ReadTimeout"
    assert relance["secondes"] > plafond                               # coupée APRÈS son délai (marge du transport)
    assert cerveau.RESERVE_SECOURS_S * 1000 <= scw.recus[0]["timeout_ms"] < MIS_DE_COTE_MS
    assert secours["secours"] is True and "echec" not in secours


# ─────────────────────────── C3 : le cas réel du 03/12, rejoué ───────────────────────────

# Durées lues dans la ligne du tour (`<CLAIRIERE_REF>/controle-trace-2026-12-03/journal_controle.txt`, champ `cerveau`) :
# l'appel en panne, la relance, le secours coupé ; le délai de l'appel en panne est leur somme (ils ont pris tout le reste).
PANNE_0312_S, RELANCE_0312_S, SECOURS_0312_S = 75.61, 83.66, 5.46
DELAI_0312_MS = int(round((PANNE_0312_S + RELANCE_0312_S + SECOURS_0312_S) * 1000))


@pytest.mark.parametrize("sabotage", [None, "relance_d_avant"])
def test_c3_cas_du_03_12_laisse_le_temps_au_secours(monkeypatch, sabotage):
    """Mistral lent à 75,61 s. Règle corrigée : pas de relance, Scaleway reçoit les 89,12 s qui restent (au-dessus de
    la réserve). Sous le levier `relance_d_avant` (la règle de #384) : la relance lente prend 83,66 s et Scaleway
    reçoit les 5,46 s du 03/12, la ligne `relance` du tour est celle du journal."""
    levier(monkeypatch, sabotage)
    c, mis, scw, _ = client([(PANNE_0312_S, lent()), (RELANCE_0312_S, lent())],
                            [(30.0, reponse("glm-5.3"))])
    c.chat.complete(**{**DEMANDE, "timeout_ms": DELAI_0312_MS})
    if sabotage:
        assert len(mis.recus) == 2 and scw.recus[0]["timeout_ms"] == int(SECOURS_0312_S * 1000)
        assert sv2.relances_du_tour(c.releve.fournisseurs) == [
            {"perdu_s": PANNE_0312_S, "motif": "FournisseurLent", "secondes": RELANCE_0312_S,
             "issue": "FournisseurLent"}]
        return
    assert len(mis.recus) == 1 and c.collant == "FournisseurLent"
    assert scw.recus[0]["timeout_ms"] == DELAI_0312_MS - int(PANNE_0312_S * 1000) == 89_120
    assert scw.recus[0]["timeout_ms"] >= cerveau.RESERVE_SECOURS_S * 1000
    assert sv2.relances_du_tour(c.releve.fournisseurs) is None


def test_c3_meme_muet_le_03_12_n_aurait_pas_ete_relance():
    """Le même moment avec un silence au lieu d'une lenteur : 89,12 s restants, sous le seuil de 119 s, pas de relance."""
    c, mis, scw, _ = client([(PANNE_0312_S, muet())], [(30.0, reponse("glm-5.3"))])
    c.chat.complete(**{**DEMANDE, "timeout_ms": DELAI_0312_MS})
    assert len(mis.recus) == 1 and scw.recus[0]["timeout_ms"] == 89_120
