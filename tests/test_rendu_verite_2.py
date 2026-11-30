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


# ── B38 (condition omise) : le libellé court de la 2e année garde la condition de l'arrêté ───────────────────────────

def _bloc_2e(x, mention: str) -> list[str]:
    t = _appel(x, "suites", mention=mention).splitlines()
    i = next(k for k, lg in enumerate(t) if lg.startswith("1. 2e année"))
    j = next(k for k, lg in enumerate(t) if k > i and not lg.startswith("   "))
    return t[i:j]


@avec_base
def test_libelle_2e_annee_garde_la_condition(srv):
    """B38 (banc vérité du 30/11, P8) : « MPSI [...] conduit en seconde année en MP, MPI ou PSI », la condition des
    art. 4 et 18 perdue en résumant ; la sortie ne donnait que la citation entière. La citation reste, mot pour mot."""
    b = _bloc_2e(srv, "MPSI")
    assert b[0].startswith("1. 2e année [[") and "« La classe de mathématique, physique et sciences de l'ingénieur (MPSI) " \
        "conduit en seconde année à la classe de mathématique et physique (MP) ou, dans les conditions fixées aux articles 4 " \
        "et 18 ci-dessous," in b[0]
    assert ("   Libellé à reprendre pour la 2e année : « la MPSI conduit en 2e année en MP ; en PSI ou en MPI, dans les "
            "conditions des articles 4 et 18 de l'arrêté du 10/02/1995 »") in b
    assert ("   Libellé à reprendre pour la 2e année : « la PCSI conduit en 2e année en PC ou en PSI, dans les conditions des "
            "articles 5 et 18 de l'arrêté du 10/02/1995 »") in _bloc_2e(srv, "PCSI")
    assert ("   Libellé à reprendre pour la 2e année : « la PTSI conduit en 2e année en PT ; en PSI, dans les conditions des "
            "articles 4 et 18 de l'arrêté du 10/02/1995 »") in _bloc_2e(srv, "PTSI")
    assert ("   Libellé à reprendre pour la 2e année : « la MP2I conduit en 2e année en MP, en MPI ou en PSI, dans les "
            "conditions des articles 4-1 et 18 de l'arrêté du 10/02/1995 »") in _bloc_2e(srv, "MP2I")
    # une voie sans condition (même nom en 2e année) ne reçoit pas de libellé
    assert not any("Libellé à reprendre pour la 2e année" in lg for lg in _bloc_2e(srv, "TSI"))


@avec_base
def test_levier_libelle_2e_absent_rougit(srv, levier):
    levier("prepa_libelle_2e_absent")
    assert not any("Libellé à reprendre pour la 2e année" in lg for lg in _bloc_2e(srv, "MPSI"))


# ── B772 : un « non disponible » sur un coût n'est pas la preuve que l'établissement ne le publie pas ─────────────────

def _ligne(x, fid: str, debut: str) -> str:
    return next(lg for lg in _appel(x, "lire_fiche", ids=[fid], detail=True).splitlines() if lg.startswith(debut))


@avec_base
def test_cout_non_disponible_porte_la_reserve(srv):
    """B772 (banc vérité du 30/11, Q5) : « Coût : non disponible (aucune formation de ce lieu d'enseignement dans les
    données de l'Onisep) » rendu « l'Institut Catholique ne publie pas le sien ». Même réserve que l'alternance."""
    assert _ligne(srv, "psup:27793", "- Coût : ").startswith(
        "- Coût : non disponible (aucune formation de ce lieu d'enseignement dans les données de l'Onisep ; ce n'est pas "
        "la preuve que l'établissement ne publie pas son coût)")


@avec_base
def test_sante_hors_des_10_porte_la_reserve_et_pages_consultees_non(srv):
    """Les deux champs santé dont l'absence vient de notre couverture (« université hors des 10 dont les places publiées
    sont reprises ici », 522 fiches chacun, mesure du 30/11) ; une raison qui dit déjà ce qui a été consulté (« sur les
    pages consultées ») ne la reçoit pas."""
    assert "ce n'est pas la preuve que l'université ne publie pas de taux de passage)" in _ligne(
        srv, "psup:26472", "- Passage en MMOPK publié par l'université : ")
    assert "ce n'est pas la preuve que l'université ne publie pas ses places)" in _appel(
        srv, "lire_fiche", ids=["psup:26472"], detail=True)
    assert "ce n'est pas la preuve" not in _ligne(srv, "psup:26607", "- Passage en MMOPK publié par l'université : ")


@avec_base
def test_levier_absence_sans_reserve_rougit(srv, levier):
    levier("absence_sans_reserve")
    assert "ce n'est pas la preuve" not in _ligne(srv, "psup:27793", "- Coût : ")


# ── B780 : une définition de « formation sélective », sources lues avant d'écrire ─────────────────────────────────

def test_definition_selective_cite_ses_copies_mot_pour_mot():
    """Les deux citations de la définition sont dans les copies du corpus de procédures, et ces copies sont celles que
    `data/procedures/sources.json` enregistre (sha256). Une citation retouchée ou une copie changée rougit."""
    import hashlib
    sources = json.loads((RACINE / "data/procedures/sources.json").read_text(encoding="utf-8"))
    items = sources if isinstance(sources, list) else sources.get("sources", sources)
    items = items if isinstance(items, list) else list(items.values())
    vus = 0
    for c in o.CITATIONS_SELECTIVE:
        src = next(x for x in items if x.get("source_id") == c["source_id"])
        copie = (RACINE / src["copie"]).read_bytes()
        assert hashlib.sha256(copie).hexdigest() == src["sha256_copie"]
        assert src["sha256_copie"].startswith(c["sha"])
        assert c["citation"] in copie.decode("utf-8")
        assert f"« {c['citation']} »" in o.definition_selective()
        vus += 1
    assert vus == 2     # une preuve sur zéro citation ne passe pas


@avec_base
def test_fiche_selective_avec_taux_recoit_la_definition_une_fois(srv):
    """B780 (banc vérité du 30/11, V-INF-05 t2) : « tu paies pour entrer sans sélection » sur deux fiches « formation
    sélective » à taux d'accès 83 % et 85 % ; la non sélective avait une définition, la sélective aucune."""
    t = _appel(srv, "lire_fiche", ids=["psup:130", "psup:167", "psup:23855", "psup:14836"], detail=True)
    assert t.count("- Définition, formation sélective : ") == 1
    # une fiche non sélective seule ne la reçoit pas
    assert "Définition, formation sélective" not in _appel(srv, "lire_fiche", ids=["psup:23855"], detail=True)


@avec_base
def test_levier_selective_sans_definition_rougit(srv, levier):
    levier("selective_sans_definition")
    assert "Définition, formation sélective" not in _appel(srv, "lire_fiche", ids=["psup:130"], detail=True)
