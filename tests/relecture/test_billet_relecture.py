"""Billet v1 portant `relecture` (contrat v2, A modifié par O1) : vecteurs BR1 à BR11 de
`docs/comptes/CONTRACT-vecteurs-relecture.json`, validés par Claudette 1 contre le site le 12/11."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from src.api.billet import BilletRefuse, verifier

V = json.loads(Path("docs/comptes/CONTRACT-vecteurs-relecture.json").read_text(encoding="utf-8"))


@pytest.fixture(autouse=True)
def _secret(monkeypatch):
    monkeypatch.setenv("CLAIRIERE_BILLET_SECRET", V["secrets_de_test"]["billet"])
    monkeypatch.delenv("CLAIRIERE_BILLET_SECRET_PRECEDENT", raising=False)
    monkeypatch.delenv("ORIENTIA_SABOTAGE_PROD", raising=False)


@pytest.mark.parametrize("vecteur", V["billets"], ids=lambda b: b["id"])
def test_vecteurs_billets(vecteur):
    if vecteur["valide"]:
        b = verifier(vecteur["billet"], V["cid"], maintenant=V["maintenant"])
        assert b.relecture is vecteur["relecture_effective"] and b.anomalie == vecteur["anomalie"]
    else:
        with pytest.raises(BilletRefuse) as e:
            verifier(vecteur["billet"], V["cid"], maintenant=V["maintenant"])
        assert e.value.motif == vecteur["motif"]


def test_le_billet_v1_d_avant_reste_valide_et_sans_relecture():
    v1 = json.loads(Path("docs/comptes/CONTRACT-vecteurs.json").read_text(encoding="utf-8"))
    b = verifier(v1["billets"][0]["billet"], v1["cid"], maintenant=v1["maintenant"])
    assert b.relecture is False
