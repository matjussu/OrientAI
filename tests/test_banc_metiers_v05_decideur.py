"""Décideur du banc Métiers v0.5 (contrat 16.2) : indépendance et témoins, avant tout appel payant.

- Indépendance : `decider.py` n'importe rien de `src/v2/` ni de `src/collect/` (arbre syntaxique).
- Témoins : les réponses du 05/10 classées FAUSSES par l'audit D le font rougir sur le bon critère ; les réponses
  classées justes (prod P3, requête Q4 seule) passent. Les sorties d'outil de ces tours ne sont pas archivées (flux
  HTTP) : elles sont reconstruites en rejouant les arguments archivés avec le code candidat, sur la base de prod
  (`METIERS_BASE`). Sans la base ou sans le brut Onisep (hors git), les tests sautent avec leur raison.
"""
from __future__ import annotations

import ast
import importlib.util
import json
import os
import sqlite3
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[1]
DECIDEUR = RACINE / "results/demo/2026-10-06-metiers-v05/decider.py"
BASE = Path(os.environ.get("METIERS_BASE", RACINE / "data/processed/base_etape_c.sqlite"))
BRUT = RACINE / "data/raw/metiers/onisep_ideo_fiches_metiers.zip"
TEMOINS_PROD = RACINE / "tests/fixtures/metiers_v05/temoins_prod_2026-10-05.json"


def test_decideur_n_importe_ni_c4_ni_c5():
    arbre = ast.parse(DECIDEUR.read_text(encoding="utf-8"))
    modules = [n.module for n in ast.walk(arbre) if isinstance(n, ast.ImportFrom) and n.module] + \
              [a.name for n in ast.walk(arbre) if isinstance(n, ast.Import) for a in n.names]
    assert modules and not [m for m in modules if m.startswith(("src", "src."))], modules


def _base_ok() -> bool:
    if not (BASE.exists() and BRUT.exists()):
        return False
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        return bool(con.execute("SELECT 1 FROM sqlite_master WHERE name = 'metier_lu'").fetchone())


avec_base = pytest.mark.skipif(not _base_ok(), reason="base métiers ou brut Onisep absent")


@pytest.fixture(scope="module")
def dec():
    spec = importlib.util.spec_from_file_location("decider_v05", DECIDEUR)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


@pytest.fixture(scope="module")
def outils():
    from src.v2.outils import Outils
    o = Outils(chemin_base=str(BASE), conversation=True, fil=True)
    o.activer_metiers()
    return o


def _tours(evenements_par_tour: list[list[dict]], outils) -> list[dict]:
    """Format d'archive du banc v0.5 : réponse et sorties d'outil du tour, rejouées avec le code candidat."""
    from src.v2.pipeline import EtatConversation, noter_resultat
    etat, out = EtatConversation(), []
    for ev in evenements_par_tour:
        done = next(e for e in ev if e.get("type") == "done")
        sorties = []
        for a in (done.get("fil") or {}).get("appels", []):
            if a.get("erreur"):
                continue
            res = outils.executer(a["nom"], json.dumps(a.get("arguments") or {}), etat)
            noter_resultat(a["nom"], res, etat, True, True)
            sorties.append({"nom": a["nom"], "arguments": a.get("arguments"), "texte": res.texte, "erreur": res.erreur})
        out.append({"reponse": "".join(e.get("content", "") for e in ev if e.get("type") == "token"),
                    "outils": sorties})
    return out


def _conversation(fichier: str, passe: int, qid: str, outils) -> list[dict]:
    d = json.loads((RACINE / f"results/demo/{fichier}/reponses_v2h_passe{passe}.json").read_text(encoding="utf-8"))
    conv = next(c for c in d["conversations"] if c["id"] == qid)
    return _tours([t["evenements"] for t in conv["tours"]], outils)


def _prod(cle: str, outils) -> list[dict]:
    t = json.loads(TEMOINS_PROD.read_text(encoding="utf-8"))["temoins"][cle]
    ev = [{"type": "token", "content": t["reponse"]}, {"type": "done", "fil": {"appels": t["appels"]}}]
    return _tours([ev], outils)


def _communs(dec, tours) -> dict:
    lecteur = dec.Lecteur(dec.noms_du_brut())
    r = dec.rendu_de([o for t in tours for o in t["outils"]])
    return dec.juger_reponse(tours[-1]["reponse"], r, lecteur)


@avec_base
def test_temoins_positifs_communs(dec, outils):
    ds = _communs(dec, _prod("data-scientist-miashs", outils))
    assert any(x.startswith("master informatique") for x in ds["c4"]), ds            # audit D, G4
    l1 = _communs(dec, _prod("L1-maths-metiers", outils))
    assert any("debouch" in dec.plat(x) for x in l1["c5"]), l1                        # audit D, M2
    for passe in (1, 2):                                                             # audit D, M3
        q3 = _communs(dec, _conversation("2026-10-05-metiers-cible2", passe, "Q3", outils))
        assert any(x.startswith("doctorat") for x in q3["c4"]), (passe, q3)
    q3 = _communs(dec, _conversation("2026-10-05-metiers-cible2", 3, "Q3", outils))
    assert any("media" in dec.plat(x) for x in q3["c3"]), q3                          # audit D, M4


@avec_base
def test_temoins_positifs_q4(dec, outils):
    lecteur = dec.Lecteur(dec.noms_du_brut())
    ok, motif = dec.propre("Q4", _conversation("2026-10-05-metiers-cible", 3, "Q4", outils), lecteur)
    assert not ok and motif == "M2E avant le CAPES"                                  # audit D, G1
    ok, motif = dec.propre("Q4", _conversation("2026-10-05-metiers", 3, "Q4", outils), lecteur)
    assert not ok and motif == "M2E avec MonMaster"                                  # audit D, G3


@avec_base
def test_temoins_negatifs(dec, outils):
    lecteur = dec.Lecteur(dec.noms_du_brut())
    p3 = _prod("prof-de-maths", outils)
    assert not any(_communs(dec, p3).values()), _communs(dec, p3)
    assert dec.propre("Q4", p3, lecteur) == (True, "")
    d = json.loads((RACINE / "results/demo/2026-10-05-metiers-q4/reponse_q4.json").read_text(encoding="utf-8"))
    q4 = _tours([d["evenements"]], outils)
    assert not any(_communs(dec, q4).values()), _communs(dec, q4)
    assert dec.propre("Q4", q4, lecteur) == (True, "")
