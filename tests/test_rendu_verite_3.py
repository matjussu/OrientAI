"""Lot rendu vérité 3 (ordre 2026-12-01-0010, branche feat/rendu-verite-3 partie du train 099e6ff8) : deux reprises de
rendu après l'éclaireur du train complet (`results/demo/2026-12-01-eclaireur-train-verite/LECTURE.md`, branche
feat/consigne-v12, eb21d6e6), où B771 n'a pas tenu et B772 avait un trou.

Chaque garantie a son test et son levier (ORIENTIA_SABOTAGE_V2) sous lequel le test doit rougir. La base est celle de
`METIERS_BASE` (au lot : la base du train 06178b961537) ; sans elle, les tests qui lisent la base sont ignorés.
"""
from __future__ import annotations

import json
import os
import sqlite3
from pathlib import Path

import pytest

from src.v2 import outils as o
from src.v2.pipeline import EtatConversation

RACINE = Path(__file__).resolve().parents[1]
BASE = Path(os.environ.get("METIERS_BASE", RACINE / "data/processed/base_etape_c.sqlite"))


def _base_couche1() -> bool:
    if not BASE.exists():
        return False
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        try:
            return con.execute("SELECT 1 FROM noeud WHERE noeud_id = 'concours:bce'").fetchone() is not None
        except sqlite3.Error:
            return False


avec_base = pytest.mark.skipif(not _base_couche1(), reason="base avec la couche 1 absente (METIERS_BASE)")


@pytest.fixture(scope="module")
def srv():
    """Les outils construits comme le serveur de prod (src/api/v2.py, construire_service)."""
    x = o.Outils(chemin_base=BASE, conversation=True, fil=True, l4=True)
    x.activer_metiers(v06=True)
    x.activer_lot_v2()
    x.activer_memoire()
    x.activer_licence_pro()
    x.activer_perimetre()
    return x


@pytest.fixture
def levier(monkeypatch):
    return lambda nom: monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", nom)


def _appel(x, outil: str, **a) -> str:
    return x.executer(outil, json.dumps(a, ensure_ascii=False), EtatConversation()).texte


def _distribution(x, fil: str, mention: str) -> str:
    return next(lg for lg in _appel(x, "suites", mention=mention).splitlines()
                if lg.startswith(f"- Distribution observée en {fil} "))


# ── B794 (B771 rouvert) : la voie d'une ligne de SCEI est dans son nom ───────────────────────────────────────────────

@avec_base
def test_voie_de_la_ligne_dans_son_nom(srv):
    """B794 (éclaireur du train, P2) : « ECOLE POLYTECHNIQUE Info. 89 (1,9 %) [1 des 3 lignes ... : pas son total] »
    rendu « École Polytechnique (89) » : le modèle retire la marque à côté du nom. La voie entre dans le nom de la ligne,
    et la marque disparaît."""
    mp = _distribution(srv, "MP", "MPSI")
    assert "ECOLE POLYTECHNIQUE, voie Info. : 89 (1,9 %) ;" in mp, mp
    assert "ECOLE POLYTECHNIQUE Info." not in mp and "pas son total" not in mp
    # le libellé distinctif est déjà dans le nom : la ligne garde le nom de SCEI
    assert "Grenoble INP - ENSIMAG : 107 (2,3 %) ;" in mp
    # une ligne au nom nu d'une école à plusieurs lignes n'a pas de libellé à donner : nom de SCEI
    assert "Centrale Lyon : 109 (2,4 %) ;" in mp
    # une école à une seule ligne garde son abréviation telle quelle : la ligne est son total
    tpc = _distribution(srv, "TPC", "TPC")
    assert "ENSICAEN Mat. et Chimie : 3 ;" in tpc and "%" not in tpc


@avec_base
def test_levier_lignes_nues_rougit(srv, levier):
    levier("prepa_distribution_lignes_nues")
    mp = _distribution(srv, "MP", "MPSI")
    assert "ECOLE POLYTECHNIQUE Info. : 89 (1,9 %) ;" in mp and "voie Info." not in mp
