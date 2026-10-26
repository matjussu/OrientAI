"""Garde de plafond du lanceur des éclaireurs (lot 1 éco-gestion, décision de Jarvis du 22/10).

L'éclaireur du 22/10 a dépassé son plafond de 2,00 USD de 0,027 : la garde teste total + marge AVANT chaque tour, et la
marge (0,1878) était sous le coût réel d'E13 (0,344148). Ce témoin rejoue les coûts réels de ce passage
(`results/demo/2026-10-22-eco-eclaireur/reponses_eclaireur_eco_v2n.json`) à travers la fonction de garde du lanceur
(`coupe_avant_tour`) et la marge que le lanceur de l'éclaireur pose, hors ligne et sans modèle.
"""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
ICI = RACINE / "results/demo/2026-10-22-eco-eclaireur"
PLAFOND = 2.00


def _lanceur():
    spec = importlib.util.spec_from_file_location("jouer_eco", ICI / "jouer.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.J


def _couts() -> list[tuple[str, float]]:
    d = json.loads((ICI / "reponses_eclaireur_eco_v2n.json").read_text(encoding="utf-8"))
    return [(c["id"], t["cout_facture_usd"]) for c in d["conversations"] for t in c["tours"]]


def _rejouer(j, marge: float) -> tuple[float, list[str]]:
    total, joues = 0.0, []
    for qid, cout in _couts():
        if j.coupe_avant_tour(total, total, marge, PLAFOND, None):
            break
        total, joues = total + cout, [*joues, qid]
    return round(total, 6), joues


def test_couts_du_passage_du_22_10():
    couts = _couts()
    assert len(couts) == 13 and round(sum(c for _, c in couts), 6) == 2.027162      # rapport du passage


def test_ancienne_marge_laisse_depasser():
    # Témoin rouge : sans lui, « la nouvelle marge tient » ne prouverait pas que la garde sait laisser passer.
    total, joues = _rejouer(_lanceur(), 0.1878)
    assert total > PLAFOND and joues[-1] == "E13"


def test_marge_du_lanceur_coupe_avant_e13():
    j = _lanceur()
    assert j.MARGE_TOUR_USD >= max(c for _, c in _couts())
    total, joues = _rejouer(j, j.MARGE_TOUR_USD)
    assert total <= PLAFOND and "E13" not in joues and joues[-1] == "E12"
