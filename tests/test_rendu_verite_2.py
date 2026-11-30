"""Lot rendu vérité 2 (ordre 2026-11-30-2105, conception `docs/cerveau/v2/CONCEPTION-v12-texte-du-modele.md` de la
branche feat/consigne-v12) : quatre défauts de vérité du texte du modèle venus d'une sortie d'outil ambiguë ou muette,
vus au banc vérité du 30/11 (`results/demo/2026-11-30-banc-verite/`, branche docs/banc-verite-2026-11-30).

Chaque garantie a son test et son levier (ORIENTIA_SABOTAGE_V2) sous lequel le test doit rougir. La base est celle de
`METIERS_BASE` (au lot : la base de la prod 9956b97769a3) ; sans elle, les tests qui lisent la base sont ignorés.
"""
from __future__ import annotations

import json
import os
import sqlite3
from pathlib import Path

import pytest

from src.v2 import outils as o
from src.v2 import prepas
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


# ── B771 : une ligne de la distribution n'est pas le total de l'école ─────────────────────────────────────────────

def test_cle_ecole_regroupe_les_lignes_d_une_ecole():
    """La clé d'école : le nom avant le premier tiret, sans parenthèse finale ni abréviation de voie de SCEI. Les trois
    lignes de l'X en MP (relues dans prepas_scei_2026.json le 30/11 : « ECOLE POLYTECHNIQUE Info. », « ... P&SI »,
    et « ECOLE POLYTECHNIQUE (MP,MPI,PCI,PSI,PT,BCPST) » du concours pour candidats étrangers) ont la même clé ; deux
    écoles Centrale de villes différentes, non."""
    c = prepas.cle_ecole
    assert c("ECOLE POLYTECHNIQUE Info.") == c("ECOLE POLYTECHNIQUE P&SI") == c("ECOLE POLYTECHNIQUE (MP,MPI,PCI,PSI,PT,BCPST)")
    assert c("ENS de Lyon Info.") == c("ENS de Lyon")
    assert c("ESPCI Paris P&SI Etr.") == c("ESPCI Paris")
    assert c("ENSICAEN Mat. et Chimie") == c("ENSICAEN")
    assert c("Centrale Lyon - CI") == c("Centrale Lyon") != c("Centrale Nantes")
    assert c("ENS Paris-Saclay MP") != c("ENS Rennes MP")


@avec_base
def test_ligne_d_une_ecole_a_plusieurs_lignes_dit_qu_elle_n_est_pas_son_total(srv):
    """B771 (banc vérité du 30/11, P2) : « ECOLE POLYTECHNIQUE Info. 89 » rendu « École Polytechnique (89) » par le
    modèle, comme si c'était le total de l'école ; l'avertissement était en tête de liste, loin de la ligne."""
    ligne = _distribution(srv, "MP", "MPSI")
    assert "ECOLE POLYTECHNIQUE Info. 89 (1,9 %) [1 des 3 lignes « ECOLE POLYTECHNIQUE » de SCEI en MP : pas son total]" in ligne
    # une ligne seule de son école ne reçoit rien
    mpi = _distribution(srv, "MPI", "MP2I")
    assert "TELECOM Nancy 42 (4,5 %) ;" in mpi
    # sans pourcentage (moins de 100 intégrés), la marque suit le nombre
    tpc = _distribution(srv, "TPC", "TPC")
    assert "%" not in tpc


@avec_base
def test_levier_lignes_nues_rougit(srv, levier):
    levier("prepa_distribution_lignes_nues")
    ligne = _distribution(srv, "MP", "MPSI")
    assert "ECOLE POLYTECHNIQUE Info. 89 (1,9 %) ;" in ligne and "pas son total" not in ligne
