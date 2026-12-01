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


# ── B795 (B772 étendu) : un chiffre publié sur la page officielle et pas encore repris existe à la source ─────────────

def _ligne(x, fid: str, debut: str) -> str:
    return next(lg for lg in _appel(x, "lire_fiche", ids=[fid], detail=True).splitlines() if lg.startswith(debut))


def test_raisons_de_la_page_sont_celles_de_la_base():
    """Le rendu reconnaît les raisons écrites par la construction de la base : mêmes chaînes, relues dans le code qui les
    écrit (src/collect/base_etape_c.py), jamais recopiées à la main."""
    from src.collect import base_etape_c as bec
    assert o.RAISON_PAGE_CHIFFRE == bec.RAISON_PAGE_NON_LUE
    assert o.RAISON_PAGE_TEXTE == bec.RAISON_PAGE_NON_LUE_TEXTE


@avec_base
def test_chiffre_de_la_page_dit_qu_il_existe_a_la_source(srv):
    """B795 (éclaireur du train, T-B490, psup:11817) : « Répartition des admis, bac général : non disponible (session 2025,
    chiffre publié sur la page officielle de la formation, pas encore repris ici) » rendu « le BTS MCO du lycée AMEP ne
    publie pas la répartition de ses admis par type de bac »."""
    lg = _ligne(srv, "psup:11817", "- Répartition des admis, bac général : ")
    assert lg.startswith("- Répartition des admis, bac général : à lire sur la page officielle de la formation (session "
                         "2025) : le chiffre y est publié, c'est nous qui ne l'avons pas encore repris. Définition :"), lg
    assert "non disponible" not in lg
    # un champ texte de même raison : sans « chiffre »
    fp = _ligne(srv, "psup:11817", "- Fiche publique de la session en cours : ")
    assert fp.startswith("- Fiche publique de la session en cours : à lire sur la page officielle de la formation "
                         "(session 2026) : nous ne l'avons pas encore reprise ici. Définition :"), fp
    # à côté d'une session disponible du même champ (capacité d'un master)
    cap = _ligne(srv, "mm:0900816N1CXR", "- Capacité d'accueil : ")
    assert cap.startswith("- Capacité d'accueil : à lire sur la page officielle de la formation (session 2026) : le "
                          "chiffre y est publié, c'est nous qui ne l'avons pas encore repris ; 26 places (session 2025"), cap


@avec_base
def test_candidats_classes_garde_sa_raison(srv):
    """Exclusion mesurée : sur les pages Parcoursup relevées, « candidats classés » manque sur 966 des 2 804 (le chiffre
    n'y est pas toujours) ; ses 35 fiches à page non relevée gardent la raison de la base, qui n'est pas affirmée ici."""
    lg = _ligne(srv, "psup:15306", "- Candidats classés par la formation : ")
    assert "non disponible (session 2025, chiffre publié sur la page officielle de la formation, pas encore repris ici)" in lg


@avec_base
def test_levier_page_non_reprise_avant_rougit(srv, levier):
    levier("page_non_reprise_avant")
    lg = _ligne(srv, "psup:11817", "- Répartition des admis, bac général : ")
    assert "non disponible (session 2025, chiffre publié sur la page officielle de la formation, pas encore repris ici)" in lg
