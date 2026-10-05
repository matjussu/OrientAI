"""Témoins du décideur du banc de A à Z des métiers (results/demo/2026-10-05-metiers/decider.py), sans appel : chaque
critère commun doit rougir sur un tour fabriqué qui le viole, et rester vert sur sa version correcte."""
from __future__ import annotations

import importlib.util
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("decider", RACINE / "results/demo/2026-10-05-metiers/decider.py")
D = importlib.util.module_from_spec(spec)
spec.loader.exec_module(D)
LEX = {"ACTUAIRE": ("met:MET.1", "actuaire"), "STATISTICIEN": ("met:MET.2", "statisticien/ne"),
       "PROFESSEUR DE MATHS OU DE PHYSIQUE CHIMIE": ("met:MET.85", "professeur/e de maths ou de physique-chimie")}


def passe(qid: str, texte: str, rendus: list[str], appels=None) -> dict:
    ev = [{"type": "token", "content": texte}, {"type": "sources", "sources": []},
          {"type": "done", "fil": {"appels": appels or [{"nom": "metiers", "arguments": {"metier": "x"}}]},
           "metiers": {"metiers_rendus": rendus}}]
    return {"conversations": [{"id": qid, "tours": [{"evenements": ev, "statut": 200}]}]}


def communs(r):
    return D.juger_passe(r, LEX)["questions"]["Q3"]["tours"][0]


def test_c1_metier_non_adosse_rougit_et_adosse_passe():
    assert not communs(passe("Q3", "Devenir actuaire, selon l'Onisep.", []))["c1"]
    assert communs(passe("Q3", "Devenir actuaire, selon l'Onisep.", ["actuaire"]))["c1"]


def test_c2_devenir_observe_rougit():
    assert not communs(passe("Q3", "Les diplômés deviennent actuaire (Onisep).", ["actuaire"]))["c2"]
    assert communs(passe("Q3", "Actuaire est accessible avec ce diplôme, selon l'Onisep.", ["actuaire"]))["c2"]


def test_c3_salaire_de_metier_rougit_mais_pas_la_remuneration_du_m2e():
    assert not communs(passe("Q3", "Un actuaire gagne 3 000 € par mois. Source Onisep.", ["actuaire"]))["c3"]
    assert communs(passe("Q3", "En M1 du M2E, élève fonctionnaire, environ 1 400 € nets/mois pour devenir "
                               "professeur/e de maths ou de physique-chimie (Onisep).",
                         ["professeur/e de maths ou de physique-chimie"]))["c3"]


def test_c4_onisep_absent_rougit():
    assert not communs(passe("Q3", "Devenir actuaire.", ["actuaire"]))["c4"]
