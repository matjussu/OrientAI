"""Module des contrôles de clarté (`src/eval/clarte.py`, ordre 2026-10-14-1040) : témoins, et parité avec les valeurs
de la faisabilité #273 (`docs/v2/mesures/clarte_v2m.json`) sur les réponses archivées du banc v2l."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from src.eval import clarte

RACINE = Path(__file__).resolve().parents[1]
BANC = RACINE / "results/multiversion/2026-10-13_recette_v2l"
REF = json.loads((RACINE / "docs/v2/mesures/clarte_v2m.json").read_text(encoding="utf-8"))


def _resume(version: str) -> dict:
    tours = [json.loads(lg) for lg in (BANC / f"{version}__vertical.jsonl").read_text(encoding="utf-8").splitlines()
             if lg.strip()]
    return clarte.resumer([clarte.mesurer(r["answer"], r["question"]) for r in tours if r.get("answer")])


def test_temoins_verts():
    clarte.temoins()


def test_temoins_rougissent_si_un_detecteur_est_aveugle(monkeypatch):
    monkeypatch.setattr(clarte, "puces", lambda c: 0)
    with pytest.raises(AssertionError, match="puces vues"):
        clarte.temoins()


@pytest.mark.parametrize("version", ["v2l", "v2i", "chatgpt_web"])
def test_parite_avec_la_faisabilite_273(version):
    nouveau = _resume(version)
    ref = REF["versions"][version]["resume"]
    plat = {**nouveau["robustes"], **nouveau["approximatifs"], "n": nouveau["n"]}
    communs = [k for k in ref if k in plat]
    assert len(communs) >= 19, communs          # tous les comptes de #273 sauf les corrélations
    for k in communs:
        attendu = ref[k] if not isinstance(ref[k], list) else [list(x) for x in ref[k]]
        obtenu = plat[k] if not isinstance(plat[k], list) else [list(x) for x in plat[k]]
        assert obtenu == attendu, (version, k)


def test_puces_mesurees_sur_v2l_et_chatgpt():
    v2l, gpt = _resume("v2l")["robustes"], _resume("chatgpt_web")["robustes"]
    assert (v2l["reponses_avec_puces"], v2l["puces_mediane"]) == (78, 8)
    assert gpt["puces_mediane"] < v2l["puces_mediane"]
