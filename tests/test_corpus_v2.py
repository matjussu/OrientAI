"""Corpus du lot v2 : fiche « Comment je fonctionne » et repères comme sources, droits d'inscription (service-public),
gate Mistral, compte de formations de la fiche contre la base servie (Matteo 12283). Hors ligne : recherche lexicale."""
from __future__ import annotations

import sqlite3
from pathlib import Path

import pytest

from src.v2 import connaissance as cn
from src.v2 import verificateur as vf

BASE = Path("data/processed/base_etape_c.sqlite")


@pytest.fixture(scope="module")
def corpus():
    return cn.Corpus()


def test_corpus_integre():
    assert cn.controler_corpus() == []


def test_fiche_et_reperes_au_corpus(corpus):
    ids = {s["id"] for s in corpus.sections}
    assert {f"clairiere-fonctionnement-{k:02d}" for k in range(1, 7)} <= ids
    assert {f"clairiere-reperes-{k:02d}" for k in range(1, 5)} <= ids
    assert "Hébergement" not in Path("data/procedures/copies/clairiere-fonctionnement.txt").read_text(encoding="utf-8")


def test_droits_2026_2027_depuis_service_public(corpus):
    s = corpus.par_id["sp-inscription-cas-general-f36520-2-02"]
    assert corpus.sources[s["source_id"]]["licence"].startswith("Licence Ouverte")
    vals = {(v["valeur"], v["unite"]) for v in corpus.valeurs([s])}
    assert {(178.0, "eur"), (255.0, "eur"), (630.0, "eur")} <= vals
    assert not any(x["url"].startswith("https://www.etudiant.gouv.fr") for x in corpus.sources.values())


# ── compte de la fiche contre la base (12283) ───────────────────────────────────────────────
@pytest.mark.skipif(not BASE.exists(), reason="base de l'étape C absente")
def test_fiche_cite_le_compte_de_la_base_servie(corpus):
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        assert cn.ecart_compte_fiche(corpus, con) is None


def _base_factice(n: int) -> sqlite3.Connection:
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE rangement_lu (id, role, cle)")
    con.execute("CREATE TABLE formation (id, domaine)")
    con.executemany("INSERT INTO rangement_lu VALUES (?, 'principal', 'info')", [(f"psup:{k}",) for k in range(n)])
    return con


def test_le_controle_du_compte_sait_rougir(corpus):
    # Train P1 (13687) : la fiche citait 29 649 formations (base L3). Train P2 (B261) : 33 501 ; Base P2 (7bcdbbe0b031, 29/10, B246) : 33 261 rangées
    # en principal + 240 « domaine non précisé ».
    # Lot Dauphine, v2t (Matteo 13863) : 33 631, les 130 fiches nées du site de Dauphine comprises.
    assert cn.ecart_compte_fiche(corpus, _base_factice(33631)) is None
    assert cn.ecart_compte_fiche(corpus, _base_factice(33564)) == "la fiche cite 33631 formations, la base en range 33564"


def test_une_fiche_a_deux_domaines_compte_une_fois(corpus):
    con = _base_factice(33631)
    con.execute("INSERT INTO rangement_lu VALUES ('psup:0', 'principal', 'maths')")      # même fiche, second domaine
    assert cn.ecart_compte_fiche(corpus, con) is None


# ── gate Mistral ────────────────────────────────────────────────────────────────────────────
Q_MISTRAL = "Mistral conserve mes messages pour entraîner ses modèles ?"


def test_paragraphe_mistral_jamais_rendu_sans_le_gate(monkeypatch):
    monkeypatch.delenv("ORIENTIA_GATES_LEVES", raising=False)
    c = cn.Corpus()
    assert "clairiere-fonctionnement-05" in c.masquees
    assert "clairiere-fonctionnement-05" not in [s["id"] for s in c.chercher(Q_MISTRAL).sections]


def test_gate_leve_rend_le_paragraphe(monkeypatch):
    monkeypatch.setenv("ORIENTIA_GATES_LEVES", "mistral_reglage")
    c = cn.Corpus()
    assert "clairiere-fonctionnement-05" in [s["id"] for s in c.chercher(Q_MISTRAL).sections]


# ── rendu : un document Clairière n'a pas de lien ────────────────────────────────────────────
def test_source_sans_url_rendue_sans_lien(corpus):
    ligne = vf.ligne_source_procedure(corpus.sources["clairiere-fonctionnement"])
    assert ligne == "- Clairière : « Comment je fonctionne » (relu le 2026-10-13)"
    assert ", (relevé" not in ligne


# ── la fiche ne concourt que pour une question sur Claire (rappel G6 servi gardé à 18/25) ──────
def test_fiche_trouvee_pour_une_question_sur_claire(corpus):
    for q in ("quelles données as-tu sur moi ?", "tu gardes mes conversations ?", "d'où viennent tes chiffres ?"):
        assert any(s["id"].startswith("clairiere-fonctionnement") for s in corpus.chercher(q).sections), q


def test_fiche_absente_d_une_question_de_procedure(corpus):
    for q in ("Comment demander une césure ?", "Par où on passe pour entrer en kiné ?", "Quand ouvre Parcoursup ?"):
        assert not any(s["id"].startswith("clairiere-fonctionnement") for s in corpus.chercher(q).sections), q
    assert corpus.chercher("Comment demander une césure ?", theme="T0").mode == "lexicale"   # T0 demandé : admise


# ── mode servi (mixte) : une question sur Claire reçoit la fiche sans le seuil ─────────────────
import numpy as np  # noqa: E402

SONDES = Path("docs/v2/mesures/acces_v2_sondes.npz")


def _vecteur(q):
    z = np.load(SONDES)
    return dict(zip(map(str, z["questions"]), z["vecteurs"]))[q]


@pytest.mark.skipif(not SONDES.exists(), reason="vecteurs des sondes absents")
def test_question_sur_claire_recoit_la_fiche_en_mode_mixte(monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    c = cn.Corpus(config_index="page")
    q = "quelles données as-tu sur moi ?"
    ids = [s["id"] for s in c.chercher(q, vecteur=_vecteur(q)).sections]
    assert ids[:2] and all(i.startswith("clairiere-fonctionnement") for i in ids[:2])


@pytest.mark.skipif(not SONDES.exists(), reason="vecteurs des sondes absents")
def test_levier_fiche_au_seuil(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "fiche_au_seuil")
    c = cn.Corpus(config_index="page")
    q = "quelles données as-tu sur moi ?"
    assert not c.chercher(q, vecteur=_vecteur(q)).sections       # sous 0,82 : rien, comme avant le routage


@pytest.mark.skipif(not BASE.exists(), reason="base de l'étape C absente")
def test_demarrage_v2s_refuse_une_fiche_au_compte_faux(monkeypatch):
    """Matteo 12283, appliqué au démarrage : une fiche qui ne cite plus le compte de la base servie arrête la version
    servie (v2r depuis l'ordre 2026-10-27-1915, v2s depuis l'ordre 2026-10-28-0840)."""
    from src.api import v2 as sv2
    for k in ("ORIENTIA_SABOTAGE_PROD", "ORIENTIA_SABOTAGE_V2", "ORIENTIA_SABOTAGE_ROUTEUR", "ORIENTIA_BASE_C_PATH"):
        monkeypatch.delenv(k, raising=False)
    monkeypatch.setattr(sv2, "VERSION", "v2s")
    if sv2._sha256_fichier(BASE) != sv2.ATTENDU_V2S["base_sha256"]:
        pytest.skip("la base locale n'est pas la base de la v2s mesurée")
    sv2.verifier_empreintes(BASE)                                          # témoin : la vraie fiche passe
    monkeypatch.setattr(cn, "ecart_compte_fiche", lambda c, con: "la fiche cite 3408 formations, la base en range 3345")
    with pytest.raises(sv2.V2Indisponible, match="Comment je fonctionne"):
        sv2.verifier_empreintes(BASE)
