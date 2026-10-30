"""Temps normalisé (src/eval/multiversion/temps_normalise.py) : le débit du jour ne change pas le résultat, les tours
coupés ne sont jamais comptés comme tenus, un résumé sur zéro tour échoue, et le témoin sur vraies données : sur le banc
de la v2q du 27/10, recalculé au débit du jour, l'instrument n'a pas de biais."""
from __future__ import annotations

import json
import statistics
from pathlib import Path

import pytest

from src.eval.multiversion.temps_normalise import resume, temps_normalise

RACINE = Path(__file__).resolve().parents[2]
BANC_V2Q = RACINE / "results/multiversion/2026-10-27_banc_v2q/v2p__vertical.jsonl"


def ligne(sorties, secondes=None, coupes=(), filtre=0.5, outils=0.2):
    secondes = secondes or [2.8 + s / 150 for s in sorties]
    return {"id": "X", "turn": 0, "latency_s": sum(secondes) + filtre + outils,
            "appels": [{"modele": "mistral-small-2603", "type": "complete", "sortie": 30, "secondes": 0.5}]
            + [{"modele": "zai-glm-5-3", "type": "complete", "sortie": s, "secondes": t}
               for s, t in zip(sorties, secondes)],
            "trace": {"latence_s": {"filtre": filtre}, "outils": [{"secondes": outils}],
                      "appels_coupes": [{"secondes": c} for c in coupes]}}


def test_independant_du_debit_du_jour():
    """Les mêmes jetons joués à 100 ou à 220 jetons/s donnent le même temps normalisé."""
    lent = ligne([3000, 600], secondes=[2.8 + 3000 / 100, 2.8 + 600 / 100])
    rapide = ligne([3000, 600], secondes=[2.8 + 3000 / 220, 2.8 + 600 / 220])
    assert lent["latency_s"] - rapide["latency_s"] > 15
    assert temps_normalise(lent)["s"] == temps_normalise(rapide)["s"] == round(0.7 + 2 * 2.8 + 3600 / 150, 2)


def test_plus_de_jetons_plus_de_temps():
    assert temps_normalise(ligne([4000]))["s"] > temps_normalise(ligne([2000]))["s"]


def test_echeance_simulee_sur_un_tour_complet():
    assert temps_normalise(ligne([20000]))["echeance_simulee"] is True
    assert temps_normalise(ligne([2000]))["echeance_simulee"] is False


def test_tour_coupe_jamais_compte_comme_tenu():
    """Un tour coupé recalculé sous l'échéance est indéterminé, pas tenu (sa borne basse ne dit pas qu'il aurait fini)."""
    m = temps_normalise(ligne([2000], coupes=[40.0]))
    assert m["estime"] is True and m["echeance_simulee"] is None


def test_tour_coupe_dont_la_borne_depasse_deja():
    m = temps_normalise(ligne([9000, 6000], coupes=[60.0]))
    assert m["echeance_simulee"] is True


def test_echeance_du_produit_pas_celle_du_banc():
    """Un banc joué à échéance longue (aucun tour coupé) se juge à l'échéance du produit, 120 s par défaut."""
    long = ligne([20000])
    long["trace"]["echeance_s"] = 600.0
    assert temps_normalise(long)["echeance_simulee"] is True


def test_resume_sur_zero_tour_echoue():
    with pytest.raises(ValueError):
        resume([])
    with pytest.raises(ValueError):
        resume([{"id": "C", "turn": 0, "trace": {"court_circuit": True}}])


def test_ligne_sans_trace_echoue():
    with pytest.raises(ValueError):
        temps_normalise({"id": "X", "turn": 0, "appels": []})


@pytest.mark.skipif(not BANC_V2Q.exists(), reason="traces du banc de la v2q absentes")
def test_temoin_vraies_donnees_sans_biais_au_debit_du_jour():
    """Banc de la v2q du 27/10 (v2p, Scaleway) : au débit du jour (149 jetons/s, régression de phase0.txt §11), le
    temps normalisé des tours complets colle au temps réel en médiane (écart signé -0,2 s mesuré le 30/10)."""
    lignes = [json.loads(x) for x in BANC_V2Q.open(encoding="utf-8")]
    complets = [x for x in lignes if not x["trace"].get("appels_coupes")]
    assert len(complets) >= 50
    ecarts = [temps_normalise(x, debit=149.0)["s"] - x["latency_s"] for x in complets]
    assert abs(statistics.median(ecarts)) < 2.0


@pytest.mark.skipif(not BANC_V2Q.exists(), reason="traces du banc de la v2q absentes")
def test_temoin_vraies_donnees_aucun_tour_coupe_compte_tenu():
    """Les 26 tours coupés de ce banc, recalculés au débit du jour, retombent souvent sous 120 s : la première version de
    l'instrument (un booléen, « temps normalisé > 120 s ») en comptait 17 comme tenus, et ce test rougissait sur elle
    (mesuré le 30/10)."""
    lignes = [json.loads(x) for x in BANC_V2Q.open(encoding="utf-8")]
    coupes = [x for x in lignes if x["trace"].get("echeance")]
    assert len(coupes) == 26
    simulees = [temps_normalise(x, debit=149.0)["echeance_simulee"] for x in coupes]
    assert False not in simulees and simulees.count(None) > 10
