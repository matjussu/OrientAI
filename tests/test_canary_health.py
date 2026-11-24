"""Le canary de prod rougit sur chaque écart et ne sort jamais vert sans empreintes (règle 9 : il sait échouer).

Depuis le lot 3 (retrait du v1, ordre 2026-10-01-1412), il ne vérifie plus que le v2.
"""
from __future__ import annotations

import json

from scripts.prod.canary_health import ATTENDU, ecarts, main
from src.api import cerveau

ATT = json.loads(ATTENDU.read_text(encoding="utf-8"))
# /health sain après le lot 3 : forme rendue par src/api/server.py (champs du v1 à null) ; bloc `cerveau` depuis l'ordre
# 2026-10-20-1015 ; depuis l'inversion (ordre 2026-11-24-0720), le fichier exige un secours : Mistral, secours Scaleway.
SAIN = {"ok": True, "version": "v2e5", "pipeline_loaded": False, "index_size": None, "provenance": None,
        "v2": {**ATT["v2"], "cerveau": cerveau.sante({"demande": "mistral", "actif": "mistral", "secours": "scaleway",
                                                      "anomalie": None}),
               # Ordre 2026-11-02-1515 : le fichier porte `verificateurs_permis`, le bloc est exigé.
               "verificateur": {"mode": "actif", "demande": "actif", "anomalie": None},
               # Ordre 2026-11-02-1710 : de même `echeances_permises`.
               "limite_tour": {"echeance_s": 120.0, "route_s": 150.0, "demande": None, "anomalie": None}},
        "signalements_ecriture": {"ok": True, "mesure_le": "2026-10-16T13:30:56+00:00"}}


def test_sain_est_vert():
    assert ecarts(SAIN, ATT) == []


def test_le_fichier_ne_porte_plus_le_v1():
    assert "v1" not in ATT and ATT["v2"]["ok"] is True


def test_ok_faux_rougit():
    assert ecarts({**SAIN, "ok": False}, ATT)


def test_chaque_empreinte_v2_fausse_rougit():
    for k in ATT["v2"]:
        faux = {**SAIN, "v2": {**SAIN["v2"], k: "000000000000"}}
        assert ecarts(faux, ATT), k


def test_bloc_v2_absent_de_health_rougit():
    assert ecarts({k: v for k, v in SAIN.items() if k != "v2"}, ATT)
    assert ecarts({**SAIN, "v2": {"ok": False, "raison": "base C absente"}}, ATT)


def test_cle_mistral_refusee_rougit():
    assert ecarts({**SAIN, "mistral_cle": {"actif": True, "ok": False, "statut": 401}}, ATT)
    assert not ecarts({**SAIN, "mistral_cle": {"actif": True, "ok": True, "statut": 200}}, ATT)
    assert not ecarts({**SAIN, "mistral_cle": {"actif": False}}, ATT)


def test_fichier_sans_v2_rougit():
    assert ecarts(SAIN, {"url": ATT["url"]})
    assert ecarts(SAIN, {"v2": None})
    assert ecarts(SAIN, {"v2": {}})


def test_non_arme_ou_injoignable_rougit(tmp_path):
    assert main(["--attendu", str(tmp_path / "absent.json")]) == 1
    assert main(["--url", "http://127.0.0.1:9", "--attendu", str(ATTENDU)]) == 1


def test_ecriture_des_signalements_impossible_rougit():
    assert ecarts({**SAIN, "signalements_ecriture": {"ok": False, "raison": "PermissionError: Permission denied"}}, ATT)
    assert not ecarts({**SAIN, "signalements_ecriture": {"ok": True, "mesure_le": "2026-10-16T13:00:00+00:00"}}, ATT)


def test_bloc_ecriture_absent_rougit_seulement_si_le_fichier_l_exige():
    # Avant le déploiement du moteur qui le sert, la prod ne l'a pas : le drapeau se lève après (docstring du canary).
    sans = {k: v for k, v in SAIN.items() if k != "signalements_ecriture"}
    assert not ecarts(sans, {**ATT, "exige_signalements_ecriture": False})
    assert ecarts(sans, {**ATT, "exige_signalements_ecriture": True})


def test_le_fichier_exige_le_bloc_depuis_le_deploiement_de_c5():
    # Drapeau levé après le déploiement de #277 (e1ecab20, 16/10 13:31Z) : la prod sert le bloc.
    assert ATT["exige_signalements_ecriture"] is True


def test_canary_voit_le_budget_et_le_billet():
    from scripts.prod.canary_health import ecarts_comptes
    assert ecarts_comptes({}) == []     # moteur d'avant L1 : rien à dire
    sain = {"budget": {"anomalie": None, "sabotage": None, "classes_en_pause": []}, "billet": {"etat": "exige", "secret": True, "anomalie": None, "sabotage": None}}
    assert ecarts_comptes(sain) == []
    assert "pause" in ecarts_comptes({"budget": {"classes_en_pause": ["gratuit"], "depense_usd": 24, "plafond_usd": 30}})[0]
    assert "levier" in ecarts_comptes({"budget": {"sabotage": "budget_inerte"}})[0]
    assert "illisible" in ecarts_comptes({"budget": {"anomalie": "illisible"}})[0]
    assert "levier" in ecarts_comptes({"billet": {"sabotage": "billet_non_verifie"}})[0]
    assert "sans secret" in ecarts_comptes({"billet": {"etat": "exige", "secret": False}})[0]
