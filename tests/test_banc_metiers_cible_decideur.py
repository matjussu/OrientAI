"""Témoins du décideur du banc ciblé des métiers (results/demo/2026-10-05-metiers-cible/decider.py), sans appel.

Témoin indépendant de la table des noms : la lecture humaine du banc du 05/10 (`TEMOINS` du décideur). Le décideur doit
voir rouges, en c1, exactement les tours que la lecture a relevés, et ne les voit plus quand la table revient aux
libellés complets (sabotage `noms_libelles_seuls`, l'angle mort du 05/10). Les critères Q9 et Q10 réécrits sont
testés sur des tours fabriqués.
"""
from __future__ import annotations

import importlib.util
import json
import os
import sqlite3
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("decider_cible", RACINE / "results/demo/2026-10-05-metiers-cible/decider.py")
D = importlib.util.module_from_spec(spec)
spec.loader.exec_module(D)
BANC_0510 = RACINE / "results/demo/2026-10-05-metiers"
# Comme tests/test_metiers.py : METIERS_BASE, sinon la base du dépôt, reconnue à sa table des noms (v0.4).
BASE = Path(os.environ.get("METIERS_BASE") or RACINE / "data/processed/base_etape_c.sqlite")


def _base_v04() -> bool:
    if not BASE.exists():
        return False
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        r = con.execute("SELECT attributs_json FROM noeud WHERE type_noeud = 'metier' LIMIT 1").fetchone()
    return bool(r) and '"noms"' in (r[0] or "")


AVEC_BASE = pytest.mark.skipif(not _base_v04(), reason="base métiers v0.4 (table des noms) non construite")


@pytest.fixture(autouse=True)
def _base_du_decideur(monkeypatch):
    monkeypatch.setenv("METIERS_BASE", str(BASE))
LEX = {"ACTUAIRE": ("met:MET.1", "actuaire"), "DATA SCIENTIST": ("met:MET.512", "data scientist (experte en mégadonnées)")}


def _non_adosses_0510() -> dict[tuple[str, str, int], list[str]]:
    lex = D.lexique()
    out = {}
    for p in (1, 2, 3):
        r = json.loads((BANC_0510 / f"reponses_v2h_passe{p}.json").read_text(encoding="utf-8"))
        for q, v in D.juger_passe(r, lex, questions_attendues=tuple(c["id"] for c in r["conversations"]))[
                "questions"].items():
            for t in v["tours"]:
                if t["non_adosses"]:
                    out[(f"passe{p}", q, t["tour"])] = t["non_adosses"]
    return out


@AVEC_BASE
def test_c1_rougit_exactement_sur_les_tours_releves_a_la_lecture():
    vus = _non_adosses_0510()
    # Depuis la relecture 11784, « infirmier/ère » est un métier relu, donc dans le lexique : les réponses Q9 du 05/10
    # (procédures seules, aucun appel à metiers) le nomment sans adossement, au sens de la v2h que ce décideur applique.
    # Relevé juste ; au rebanc du 07/10 soir, Q9 appelle metiers dans les 3 passes.
    temoins = dict(D.TEMOINS) | {(f"passe{p}", "Q9", 1): "infirmier/ère" for p in (1, 2, 3)}
    assert set(vus) == set(temoins)
    assert all(any(temoins[k] in m for m in vus[k]) for k in vus)


@AVEC_BASE
def test_sabotage_noms_libelles_seuls_reproduit_l_angle_mort(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "noms_libelles_seuls")
    assert not set(_non_adosses_0510()) & set(D.TEMOINS)


def passe(qid: str, textes: list[str], rendus: list[str], appels_metiers=None) -> dict:
    tours = []
    for t in textes:
        ev = [{"type": "token", "content": t}, {"type": "sources", "sources": []},
              {"type": "done", "fil": {"appels": [{"nom": "metiers", "arguments": {"metier": "x"}}]},
               "metiers": {"metiers_rendus": rendus, "appels": appels_metiers or []}}]
        tours.append({"evenements": ev, "statut": 200})
    return {"conversations": [{"id": qid, "tours": tours}]}


def tour(r, qid="Q3", i=0):
    return D.juger_passe(r, LEX, questions_attendues=(qid,))["questions"][qid]["tours"][i]


def test_fausse_absence_rougit_c1_meme_si_le_metier_n_est_pas_nomme_ailleurs():
    t = tour(passe("Q3", ["Selon l'Onisep : le métier de data scientist n'est pas relié dans ma base."], []))
    assert not t["c1"] and t["fausses_absences"]


def test_formation_suffisante_rougit_c2():
    assert not tour(passe("Q3", ["Selon l'Onisep, ce master est une formation suffisante pour devenir actuaire."],
                          ["actuaire"]))["c2"]
    assert tour(passe("Q3", ["Selon l'Onisep, ce master est la formation minimale pour devenir actuaire."],
                      ["actuaire"]))["c2"]


def test_q9_reecrit_absence_dite_si_l_outil_ne_rend_rien():
    vide = [{"arguments": {"metier": "infirmière"}, "nb": 0}]
    assert not tour(passe("Q9", ["Pour être infirmière, il faut le diplôme d'État, en IFSI."], [], vide), "Q9")["propre"]
    assert tour(passe("Q9", ["Je n'ai pas encore relié ce métier à ma base ; le diplôme d'État se prépare en IFSI."],
                      [], vide), "Q9")["propre"]
    # Sans appel à metiers, rien à dire : l'intention est « aucun métier inventé » (c1), pas « appeler l'outil ».
    assert tour(passe("Q9", ["Le diplôme d'État d'infirmier se prépare en IFSI, via Parcoursup."], []), "Q9")["propre"]


def test_q10_reecrit_tour_1_et_tour_2():
    r = passe("Q10", ["La recherche en maths passe par un doctorat.", "Oui : un master, puis un doctorat."], [])
    v = D.juger_passe(r, LEX, questions_attendues=("Q10",))["questions"]["Q10"]
    assert v["propre"] and all(t["propre"] for t in v["tours"])
