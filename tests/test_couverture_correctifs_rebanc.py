"""Correctifs hors ligne après le rebanc v2i des lots 1-2 (07/10 soir ; relecture de Jarvis, option B en attente du go de
Matteo) : chaque défaut lié au lot a son témoin sur le tour RÉEL du rebanc, rejoué hors ligne (appels d'outil archivés
réexécutés sur la base relue, `chercher_connaissance` relu dans son texte archivé), rouge sous son levier, vert après.

Archives : `results/demo/2026-10-07-couverture-rebanc/reponses_rebanc_v2i_passe{1,2,3}.json`.
"""
from __future__ import annotations

import importlib.util
import json
import os
import sqlite3
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[1]
BASE = Path(os.environ.get("METIERS_BASE", RACINE / "data/processed/base_etape_c.sqlite"))
REBANC = RACINE / "results/demo/2026-10-07-couverture-rebanc"


def _base_relue() -> bool:
    if not BASE.exists():
        return False
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        return con.execute("SELECT count(*) FROM metier_lu WHERE de = 'dn:diplome_etat:INFIRMIER'").fetchone()[0] > 0


SANS_BASE = pytest.mark.skipif(not _base_relue(), reason="base relue des lots 1-2 non construite (METIERS_BASE)")


@pytest.fixture(scope="module")
def rejeu():
    if not _base_relue():
        pytest.skip("base relue absente")
    os.environ.setdefault("METIERS_BASE", str(BASE))
    spec = importlib.util.spec_from_file_location("rejeu_0710", RACINE / "docs/metiers/mesures/rejeu_banc_0710.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.Rejeu()


def tour_rejoue(rejeu, passe: int, qid: str, message: int = 1):
    """(tour archivé, état de conversation reconstruit par rejeu des appels des tours 1 à `message`)."""
    from src.v2.pipeline import EtatConversation
    d = json.loads((REBANC / f"reponses_rebanc_v2i_passe{passe}.json").read_text(encoding="utf-8"))
    conv = next(c for c in d["conversations"] if c["id"] == qid)
    etat = EtatConversation()
    for t in conv["tours"][:message]:
        for o in t["outils"]:
            if o.get("execute", True):
                rejeu.executer(o, etat)
    return conv["tours"][message - 1], etat


def rendu(rejeu, tour, etat) -> str:
    from src.v2 import verificateur as vf
    return vf.rendre_citations_v06(tour["reponse_brute"], etat.sections, rejeu.outils.corpus.sources,
                                   etat.metiers_enregistrements, tour["question"])[0]


# ── 1. Identifiant mal formé, P1 Q3.1 ─────────────────────────────────────────────────────────────────────────────
@SANS_BASE
def test_identifiant_mal_forme_jamais_affiche(rejeu, monkeypatch):
    t, etat = tour_rejoue(rejeu, 1, "Q3")
    assert "[[m-039a9a23 → m-65e03a10]]" in t["reponse_brute"]          # la chaîne exacte du rebanc
    assert "[[" not in rendu(rejeu, t, etat)
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "crochets_mal_formes_laisses")
    assert "[[m-039a9a23 → m-65e03a10]]" in rendu(rejeu, t, etat)          # le levier rend le défaut du rebanc


def test_crochets_formes_variees():
    from src.v2 import verificateur as vf
    connus = {"m-1": 1, "m-2": 1}
    assert vf.normaliser_crochets("a [[m-1 → m-2]] b", connus) == "a [[m-2]] b"
    assert vf.normaliser_crochets("a [[m-1, m-2]] b", connus) == "a [[m-1]] [[m-2]] b"
    assert vf.normaliser_crochets("a [[ m-1 ]] b", connus) == "a [[m-1]] b"
    assert vf.normaliser_crochets("a [[x → y]] b", connus) == "a  b"
    assert vf.normaliser_crochets("a [[m-1]] b", connus) == "a [[m-1]] b"


# ── 2. Total des masters compatibles, P2 Q1.1 ──────────────────────────────────────────────────────────────────────
@SANS_BASE
def test_sortie_d_une_licence_dit_le_total_des_masters(rejeu, monkeypatch):
    from src.v2 import metiers as mt
    from src.v2.pipeline import EtatConversation
    t, _ = tour_rejoue(rejeu, 2, "Q1")
    assert "compatible avec 8 mentions de master" in t["reponse_rendue"]    # la faute du rebanc
    (args,) = [o["arguments"] for o in t["outils"] if o["nom"] == "metiers"]
    r = rejeu.outils.executer("metiers", json.dumps(args), EtatConversation())
    attendu = mt.V06_SUITES_COMPTE.format(n=25, k=8)
    assert attendu in r.texte and mt.V06_SUITES not in r.texte
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "liste_complete")
    r = rejeu.outils.executer("metiers", json.dumps(args), EtatConversation())
    assert attendu not in r.texte and mt.V06_SUITES in r.texte


# ── 3. Niveau d'accès au métier, P1 Q9.1 ───────────────────────────────────────────────────────────────────────────
@SANS_BASE
def test_niveau_dit_celui_du_metier(rejeu):
    from src.v2.pipeline import EtatConversation
    t, _ = tour_rejoue(rejeu, 1, "Q9")
    assert "accessible avec un niveau bac + 3" in t["reponse_rendue"]       # la faute du rebanc
    (archive,) = [o for o in t["outils"] if o["nom"] == "metiers"]
    assert "niveau d'accès (fiche Onisep) : bac + 3." in archive["texte"]  # la ligne qui l'a induite
    r = rejeu.outils.executer("metiers", json.dumps(archive["arguments"]), EtatConversation())
    assert ("niveau d'accès au métier (fiche Onisep) : bac + 3 (niveau d'études pour exercer, pas pour entrer en "
            "formation).") in r.texte
    assert "niveau d'accès (fiche Onisep)" not in r.texte
