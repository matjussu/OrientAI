"""Limite du tour (ordre 2026-11-02-1710, décision de Matteo 14054 et 14056) : `ORIENTIA_ECHEANCE_S` lue au démarrage
(`src/api/limite_tour.py`), passée au pipeline, montrée dans `/health`, vérifiée par le canary, écrite au journal.

Garanties : la route reste au-dessus de l'échéance, et un appel n'est plus coupé à 120 s quand le tour en a 210. Levier de
falsification (règle 9) : `appel_plafonne` (ORIENTIA_SABOTAGE_V2)."""
from __future__ import annotations

import json
import logging
from pathlib import Path

import pytest

from scripts.prod.canary_health import ecarts_limite
from src.api import limite_tour as lt
from src.api import v2 as sv2
from src.v2.pipeline import ECHEANCE_S, TIMEOUT_MS, EtatConversation, Pipeline
from tests.test_v2 import FiltreFaux, ModeleFaux, OutilsFaux, _msg

RACINE = Path(__file__).resolve().parents[2]
PERMISES = json.loads((RACINE / "docs/prod/empreintes_attendues.json").read_text(encoding="utf-8"))["echeances_permises"]


@pytest.fixture(autouse=True)
def _sans_variables(monkeypatch):
    monkeypatch.delenv(lt.VARIABLE, raising=False)
    monkeypatch.delenv(lt.VARIABLE_ROUTE, raising=False)


def test_sans_variable_rien_ne_change():
    assert lt.choix() == {"demande": None, "echeance_s": 120.0, "route_s": 150.0, "anomalie": None}
    assert ECHEANCE_S == 120.0


def test_210_s_et_la_route_suit(monkeypatch):
    monkeypatch.setenv(lt.VARIABLE, "210")
    c = lt.choix()
    assert c["echeance_s"] == 210.0 and c["route_s"] == 240.0 and c["anomalie"] is None


@pytest.mark.parametrize("valeur", ["abc", "nan", "inf", "-5", "10", "231", "1e9"])
def test_valeur_invalide_defaut_et_anomalie(monkeypatch, valeur):
    monkeypatch.setenv(lt.VARIABLE, valeur)
    c = lt.choix()
    assert c["echeance_s"] == 120.0 and c["route_s"] == 150.0 and "invalide" in c["anomalie"]


def test_le_plafond_garde_la_route_sous_le_client_du_site(monkeypatch):
    """OrientAI_Platform `use-tour.ts` : STREAM_TIMEOUT_MS = 270 s."""
    monkeypatch.setenv(lt.VARIABLE, str(lt.ECHEANCE_MAX_S))
    assert lt.choix()["route_s"] < 270


@pytest.mark.parametrize("route", ["180", "210", "abc"])
def test_route_posee_trop_basse_ne_coupe_pas_le_tour(monkeypatch, route):
    monkeypatch.setenv(lt.VARIABLE, "210")
    monkeypatch.setenv(lt.VARIABLE_ROUTE, route)
    c = lt.choix()
    assert c["route_s"] == 240.0 and "au-dessus" in c["anomalie"]


def test_route_posee_au_dessus_gardee(monkeypatch):
    monkeypatch.setenv(lt.VARIABLE, "210")
    monkeypatch.setenv(lt.VARIABLE_ROUTE, "250")
    c = lt.choix()
    assert c["route_s"] == 250.0 and c["anomalie"] is None


def _delai_du_premier_appel(echeance_s):
    modele = ModeleFaux([_msg("Je n'ai pas encore lu de fiche.")])
    Pipeline(modele, outils=OutilsFaux(), classifieur=FiltreFaux(), sommeil=lambda s: None, echeance_s=echeance_s,
             horloge=lambda: 1000.0).repondre("q", EtatConversation())
    return modele.recus[0]["timeout_ms"]


def test_un_appel_a_tout_le_temps_du_tour():
    assert _delai_du_premier_appel(210.0) == 210_000


def test_falsification_appel_plafonne(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "appel_plafonne")
    assert _delai_du_premier_appel(210.0) == TIMEOUT_MS


def test_a_120_s_le_delai_d_avant():
    assert _delai_du_premier_appel(120.0) == 120_000 == TIMEOUT_MS


def test_fabrique_passe_l_echeance(monkeypatch):
    class OutilsFil:
        conversation, fil, metiers_actif = True, True, True

    monkeypatch.setenv("MISTRAL_API_KEY", "factice")
    monkeypatch.setattr(sv2, "VERSION", "v2g")
    assert sv2.fabrique_mistral(OutilsFil(), {"actif": "mistral"}, "actif", 210.0)()[1].echeance_s == 210.0
    assert sv2.fabrique_mistral(OutilsFil(), {"actif": "mistral"})()[1].echeance_s == ECHEANCE_S


def test_sante_dit_la_limite_en_dernier():
    from src.v2.conversations import Memoire
    s = sv2.ServiceV2(outils=None, fabriquer=lambda: None, memoire=Memoire(), empreinte={"src_v2_sha": "x"}).sante()
    assert list(s)[-1] == "limite_tour" and s["limite_tour"]["echeance_s"] == 120.0 and s["limite_tour"]["route_s"] == 150.0


def test_canary_accepte_120_et_210_et_rougit_sur_chaque_ecart():
    sain = {"echeance_s": 210.0, "route_s": 240.0, "demande": "210", "anomalie": None}
    assert PERMISES == [120.0, 210.0]
    assert ecarts_limite(sain, PERMISES) == [] and ecarts_limite({**sain, "echeance_s": 120.0, "route_s": 150.0}, PERMISES) == []
    assert ecarts_limite(None, PERMISES)
    assert ecarts_limite({**sain, "echeance_s": 180.0, "route_s": 210.0}, PERMISES)
    assert ecarts_limite({**sain, "route_s": 210.0}, PERMISES)
    assert ecarts_limite({**sain, "anomalie": "x"}, PERMISES)


def test_journal_porte_l_echeance(caplog):
    with caplog.at_level(logging.INFO, logger="orientia.api.v2"):
        sv2._journal("rid", "conversation-1", 0.0, r={"trace": {"echeance_s": 210.0}}, usage={})
    assert json.loads(caplog.records[0].getMessage())["echeance_s"] == 210.0


def test_la_fumee_suit_l_echeance():
    from scripts.prod.fumee_v2 import verdict_tour
    fin = {"type": "done", "garanties": {"adosses": True, "citations": True}}
    res = {"statut": 200, "latence_s": 150.0, "evenements": [{"type": "sources"}, {"type": "token"}, fin]}
    assert any("latence" in e for e in verdict_tour({}, res, []))
    assert verdict_tour({}, res, [], 215.0) == []


def _tour_vide():
    """Rejeu du 02/11, V-INF-04.1 : une fiche lue, puis deux appels sans texte (raison `length`, 16 384 jetons de réflexion)."""
    modele = ModeleFaux([_msg(appels=[("lire_fiche", {"id": "psup:7596"})]), _msg(""), _msg("")])
    return Pipeline(modele, outils=OutilsFaux(), classifieur=FiltreFaux(), sommeil=lambda s: None, echeance_s=210.0,
                    horloge=lambda: 1000.0).repondre("q", EtatConversation())


def test_reponse_vide_apres_relance_sert_le_secours():
    r = _tour_vide()
    assert r["trace"]["secours"] == "fiches" and r["trace"]["relance_vide"] and r["reponse"].strip()
    assert "réponse vide" in r["trace"]["echeance"]["motif"] and r["trace"]["brouillons"] == []


def test_falsification_vide_sans_secours(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "vide_sans_secours")
    r = _tour_vide()
    assert not r["reponse"].strip() and "secours" not in r["trace"]
