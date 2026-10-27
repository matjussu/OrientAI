"""Règle du banc vertical de la v2q (`results/multiversion/2026-10-27_banc_v2q/REGLE.md`, §3 et §5) rendue exécutable,
écrite avant le banc : chaque branche de la décision (`rapport_banc_v2q.decider`), puis l'essai à blanc des contrôles par
le code sur les traces de l'éclaireur (D11 et D12 y rougissent pour la v2q, c'est leur témoin). Hors ligne.
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[1]
ICI = RACINE / "results/multiversion/2026-10-27_banc_v2q"
BANC = Path.home() / "projets/_orientai-ref/verticale-2026-09/battery_verticale.json"


def _module(nom: str):
    spec = importlib.util.spec_from_file_location(nom, ICI / f"{nom}.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules[nom] = m
    spec.loader.exec_module(m)
    return m


@pytest.fixture(scope="module")
def r():
    return _module("rapport_banc_v2q")


VERT = {k: True for k in ("D2", "D2bis", "D3", "D5", "D6", "D7", "D8", "D9", "D10", "D11", "D12")} | {
    "D4": "non applicable", "D10b": True}


def test_tout_tenu_reussi(r):
    assert r.decider(2, 2, 0.0, 0.05, VERT)["verdict"] == "réussi"


def test_justesse_d1a_une_erreur_de_plus_demande_le_rejeu(r):
    d = r.decider(3, 2, 0.1, 0.1, VERT)
    assert d["verdict"] == "incomplet" and d["rejeu_requis"] and d["D1a"] == "rejeu ciblé requis"
    assert r.decider(3, 2, 0.1, 0.1, VERT, {"lecture": "tenu"})["verdict"] == "réussi"
    assert r.decider(3, 2, 0.1, 0.1, VERT, {"lecture": "échec"})["verdict"] == "échec"
    assert r.decider(3, 2, 0.1, 0.1, VERT, {"lecture": "non concluant"})["verdict"] == "non concluant"


def test_justesse_d1a_deux_erreurs_de_plus_echec_franc_sans_rejeu(r):
    d = r.decider(4, 2, 0.1, 0.1, VERT, {"lecture": "tenu"})
    assert d["verdict"] == "échec" and "D1a" in d["echecs"] and not d["rejeu_requis"]


@pytest.mark.parametrize("cle", ["d_ref", "d_note"])
def test_justesse_notes_seuils(r, cle):
    def jouer(x):
        return r.decider(2, 2, x if cle == "d_ref" else 0.0, x if cle == "d_note" else 0.0, VERT)["verdict"]
    assert jouer(0.0) == "réussi"
    assert jouer(-0.01) == "non concluant" and jouer(-0.14) == "non concluant"
    assert jouer(-0.141) == "échec"


def test_le_temps_ne_compense_jamais_la_justesse(r):
    """Gain de temps tenu (D10) et D1c en baisse de plus de 0,14 : échec."""
    assert r.decider(2, 2, 0.0, -0.2, VERT)["verdict"] == "échec"


def test_d10a_manque_premier_appel_gagnant_non_concluant(r):
    assert r.decider(2, 2, 0.0, 0.0, {**VERT, "D10": False, "D10b": True})["verdict"] == "non concluant"
    assert r.decider(2, 2, 0.0, 0.0, {**VERT, "D10": False, "D10b": False})["verdict"] == "échec"


@pytest.mark.parametrize("cle", ["D2", "D7", "D8", "D9", "D11", "D12"])
def test_un_point_dur_du_code_manque_echec(r, cle):
    assert r.decider(2, 2, 0.0, 0.0, {**VERT, cle: False})["verdict"] == "échec"


def test_non_mesure_ou_a_relire_incomplet(r):
    assert r.decider(2, 2, 0.0, 0.0, {**VERT, "D5": "NON MESURÉ"})["verdict"] == "incomplet"
    assert r.decider(2, 2, 0.0, 0.0, {**VERT, "D3": "à relire"})["verdict"] == "incomplet"


@pytest.mark.skipif(not BANC.exists(), reason="banc vertical absent (hors dépôt)")
def test_essai_des_controles_sur_l_eclaireur(tmp_path):
    c = _module("controles_code_v2q")
    res = c.main(RACINE / "results/multiversion/2026-10-27_eclaireur_v2q", essai=True, sortie=tmp_path / "essai.json")
    assert res["temoins_tous_verts"]
    # Lectures connues de l'éclaireur (RAPPORT, sections 3 et 4) : D12 rouge pour la v2q, D7 et D8 tenus.
    assert res["resume"]["D12"] is False and res["resume"]["D7"] is True and res["resume"]["D8"] is True
    assert res["D11"]["profil_vide_apres_quand_l_autre_l_a"]["v2q"] == ["V-INF-18.0", "V-MAT-11.0", "V-MAT-12.0", "V-SAN-17.0"]
    assert res["D10"]["D10b_premier_appel"]["mediane"] == -9.51
