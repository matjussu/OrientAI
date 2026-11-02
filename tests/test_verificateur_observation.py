"""Vérificateur en observation seule (ordre 2026-11-02-1515, décision de Matteo 14020 et 14022 ; conception :
docs/verificateur/CONCEPTION-observation.md). Doublures du modèle et des outils (tests/test_v2.py).

Garantie : en observation, le brouillon est servi sans réécriture ni retrait, et ce que le vérificateur aurait fait est
noté. Falsification (règle 9) : le levier `observation_agit` (ORIENTIA_SABOTAGE_V2) rétablit l'action du vérificateur
dans ce mode ; le témoin du mode doit alors rougir.
"""
from __future__ import annotations

import pytest

from src.v2.pipeline import EtatConversation, Pipeline, resume_verificateur
from tests.test_lecture_office_v2j import OutilsTrouve
from tests.test_v2 import FiltreFaux, ModeleFaux, OutilsFaux, _msg

BROUILLON = "Le taux d'accès est de 34 %. Tes chances sont de 80 %."
REECRIT = "Le taux d'accès est de 34 %. Je dirais 75 % de chances."


def _p(reponses, mode="observation", outils=None, **kw):
    modele, outils = ModeleFaux(reponses), outils or OutilsFaux()
    return Pipeline(modele, outils=outils, classifieur=FiltreFaux(), sommeil=lambda s: None, verificateur=mode,
                    **kw), modele, outils


def _tour_chiffre_invente(mode="observation"):
    """Un brouillon qui porte un chiffre qu'aucun outil n'a rendu (80 %) : en actif, il est réécrit puis nettoyé."""
    p, modele, _ = _p([_msg(appels=[("lire_fiche", {"id": "psup:7596"})]), _msg(BROUILLON), _msg(REECRIT)], mode)
    return p.repondre("question", EtatConversation()), modele


def _observation_tient() -> bool:
    r, modele = _tour_chiffre_invente()
    t = r["trace"]
    return (len(modele.recus) == 2 and t["brouillons"] == [BROUILLON] and r["reponse"] == BROUILLON
            and t["phrases_retirees"] == [] and t["verificateur"]["reecriture"] is True)


def test_observation_sert_le_brouillon_sans_reecriture_ni_retrait():
    assert _observation_tient()


def test_falsification_observation_agit(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "observation_agit")
    assert not _observation_tient()


def test_observation_note_ce_qui_aurait_ete_fait():
    r, _ = _tour_chiffre_invente()
    v = r["trace"]["verificateur"]
    assert v["mode"] == "observation" and v["motifs"] == ["chiffres_non_adosses"]
    assert "Ces chiffres ne sont dans aucun résultat" in v["consigne"] and "80 %" in v["consigne"]
    assert v["phrases_a_retirer"] == ["Tes chances sont de 80 %."]
    assert v["lecture_office"] == []
    assert r["trace"]["garantie_adosses"] is False      # la vérification finale mesure le texte servi


def test_actif_inchange_et_note_son_mode():
    r, modele = _tour_chiffre_invente("actif")
    assert len(modele.recus) == 3 and r["reponse"] == "Le taux d'accès est de 34 %."
    assert r["trace"]["phrases_retirees"] == ["Je dirais 75 % de chances."]
    v = r["trace"]["verificateur"]
    assert v["mode"] == "actif" and v["motifs"] == ["chiffres_non_adosses"] and v["reecriture"] is True


def test_actif_est_le_defaut():
    p = Pipeline(ModeleFaux([]), outils=OutilsFaux(), classifieur=FiltreFaux())
    assert p.verificateur == "actif"


def test_brouillon_juste_rien_a_noter():
    p, modele, _ = _p([_msg(appels=[("lire_fiche", {"id": "psup:7596"})]), _msg("Le taux d'accès est de 34 %.")])
    r = p.repondre("q", EtatConversation())
    v = r["trace"]["verificateur"]
    assert v["reecriture"] is False and v["motifs"] == [] and v["consigne"] == "" and v["phrases_a_retirer"] == []
    assert len(modele.recus) == 2


def test_lecture_d_office_eteinte_et_notee():
    p, modele, outils = _p([_msg(appels=[("trouver_formation", {"texte": "BUT info Lens"})]),
                            _msg("Le BUT [[psup:1]] est une bonne piste."), _msg("jamais demandé")],
                           outils=OutilsTrouve(), lecture_office=True)
    r = p.repondre("le BUT info de Lens ?", EtatConversation())
    assert outils.executes == ["trouver_formation"] and len(modele.recus) == 2
    v = r["trace"]["verificateur"]
    assert v["lecture_office"] == ["psup:1"] and v["motifs"] == ["lecture_office"] and v["reecriture"] is True
    assert "lecture_office" not in r["trace"]           # la clé du mode actif : fiches lues par le code


def test_mode_inconnu_refuse():
    with pytest.raises(ValueError, match="verificateur"):
        Pipeline(ModeleFaux([]), outils=OutilsFaux(), classifieur=FiltreFaux(), verificateur="eteint")


def test_resume_du_journal_sans_texte():
    r, _ = _tour_chiffre_invente()
    s = resume_verificateur(r["trace"])
    assert s == {"mode": "observation", "reecriture": True, "motifs": ["chiffres_non_adosses"], "retraits": 1,
                 "lecture_office": 0, "citation_invalide_servie": 0}
    r, _ = _tour_chiffre_invente("actif")
    assert resume_verificateur(r["trace"])["retraits"] == 1 and resume_verificateur(r["trace"])["mode"] == "actif"
    assert resume_verificateur({"court_circuit": True}) is None


def test_resume_compte_la_citation_invalide_servie():
    """Relevé C1 de la vérification finale : la protection que l'observation abandonne, comptée à part (Jarvis, 02/11)."""
    r, _ = _tour_chiffre_invente()
    t = {**r["trace"], "verification_finale": {**r["trace"]["verification_finale"],
                                                "citations_invalides": [{"id": "mm-info-plateau-05", "phrase": "x"}]}}
    assert resume_verificateur(t)["citation_invalide_servie"] == 1


def test_releve_des_journaux_compte_par_mode():
    """docs/verificateur/releve_journaux.py lit les lignes de journal telles que Railway les rend."""
    import importlib.util
    import json
    from pathlib import Path
    spec = importlib.util.spec_from_file_location(
        "releve_journaux", Path(__file__).resolve().parents[1] / "docs/verificateur/releve_journaux.py")
    rj = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rj)

    def ligne(v, latence=10.0):
        tour = {"route": "/v2/answer/stream", "request_id": "r", "latence_s": latence, **({} if v == "absent" else
                                                                                            {"verificateur": v})}
        return json.dumps({"level": "error", "message": "2026-11-02 [INFO] " + json.dumps(tour)})
    obs = {"mode": "observation", "reecriture": True, "motifs": ["chiffres_non_adosses", "citations"], "retraits": 2,
           "lecture_office": 1, "citation_invalide_servie": 1}
    brut = [ligne(obs), ligne({**obs, "reecriture": False, "motifs": [], "retraits": 0, "lecture_office": 0,
                               "citation_invalide_servie": 0}, 20.0),
            ligne(None), ligne("absent"), json.dumps({"message": "Starting Container"}), "pas du json"]
    r = rj.releve(rj.tours(brut))
    assert r["tours_lus"] == 4 and r["tours_sans_champ_verificateur"] == 1
    o = r["par_mode"]["observation"]
    assert (o["tours"], o["reecriture"], o["retraits"], o["lecture_office"], o["citation_invalide_servie"]) == (2, 1, 2, 1, 1)
    assert o["motifs"] == {"chiffres_non_adosses": 1, "citations": 1} and o["latence_mediane_s"] == 20.0
    assert r["par_mode"]["sans_brouillon"]["tours"] == 1
