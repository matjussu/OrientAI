"""Témoins du décideur du rejeu Q3 + Q4 (results/demo/2026-10-05-metiers-cible2/decider.py), sans appel : le critère Q4
réécrit (Matteo 11562) accepte la réponse Q4 de la passe 2 du banc ciblé (master nommé par sa mention officielle) et
refuse une réponse qui ne nomme le master ni « M2E » ni par sa mention ; Q3 et c1 à c4 sont ceux du banc ciblé."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("decider_cible2", RACINE / "results/demo/2026-10-05-metiers-cible2/decider.py")
D2 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(D2)
CIBLE = RACINE / "results/demo/2026-10-05-metiers-cible"


def _q4(passe: int) -> dict:
    r = json.loads((CIBLE / f"reponses_v2h_passe{passe}.json").read_text(encoding="utf-8"))
    return D2.D.tour_donnees(next(c for c in r["conversations"] if c["id"] == "Q4")["tours"][0])


def test_q4_reecrit_accepte_la_mention_officielle_du_master():
    d = _q4(2)
    assert "m2e" not in D2.D.n(d["texte"])                      # rouge au banc ciblé : « M2E » non écrit
    assert D2.PROPRES["Q4"][0](d, [])


def test_q4_reecrit_refuse_un_master_ni_m2e_ni_mention():
    d = {**_q4(2), "texte": "Passe le CAPES après ta licence (bac+3), puis fais un master."}
    assert not D2.PROPRES["Q4"][0](d, [])
    assert D2.PROPRES["Q4"][0]({**d, "texte": d["texte"].replace("un master", "le master M2E")}, [])


def test_q3_inchange():
    assert D2.PROPRES["Q3"] is D2.D.PROPRES["Q3"] or D2.PROPRES["Q3"] == D2.D.PROPRES["Q3"]
