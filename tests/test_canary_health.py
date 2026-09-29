"""Le canary de prod rougit sur chaque écart et ne sort jamais vert sans empreintes (règle 9 : il sait échouer)."""
from __future__ import annotations

import json

from scripts.prod.canary_health import ATTENDU, ecarts, main

ATT = json.loads(ATTENDU.read_text(encoding="utf-8"))
SAIN_SANS_V2 = {"ok": True, "pipeline_loaded": True, "version": ATT["v1"]["version"],
                "provenance": dict(ATT["v1"]["provenance"])}
# Le /health sain porte le bloc v2 dès que le fichier d'empreintes l'exige (lot 2, depuis la bascule du 28/09).
SAIN = {**SAIN_SANS_V2, **({"v2": dict(ATT["v2"])} if ATT.get("v2") else {})}


def test_sain_est_vert():
    assert ecarts(SAIN, ATT) == []


def test_chaque_empreinte_v1_fausse_rougit():
    for k in ATT["v1"]["provenance"]:
        faux = {**SAIN, "provenance": {**SAIN["provenance"], k: "000000000000"}}
        assert ecarts(faux, ATT), k


def test_pipeline_non_charge_rougit():
    assert ecarts({**SAIN, "pipeline_loaded": False}, ATT)


def test_v2_attendu_absent_rougit():
    att = {**ATT, "v2": {"src_v2_sha": "e7a56e1904ce"}}
    assert ecarts(SAIN_SANS_V2, att)
    assert ecarts({**SAIN_SANS_V2, "v2": {"src_v2_sha": "autre"}}, att)
    assert not ecarts({**SAIN_SANS_V2, "v2": {"src_v2_sha": "e7a56e1904ce"}}, att)


def test_chaque_empreinte_v2_fausse_rougit():
    assert ATT.get("v2"), "le fichier d'empreintes doit porter le bloc v2 depuis la bascule du 28/09"
    for k in ATT["v2"]:
        faux = {**SAIN, "v2": {**SAIN["v2"], k: "000000000000"}}
        assert ecarts(faux, ATT), k


def test_cle_mistral_refusee_rougit():
    assert ecarts({**SAIN, "mistral_cle": {"actif": True, "ok": False, "statut": 401}}, ATT)
    assert not ecarts({**SAIN, "mistral_cle": {"actif": True, "ok": True, "statut": 200}}, ATT)
    assert not ecarts({**SAIN, "mistral_cle": {"actif": False}}, ATT)


def test_fichier_sans_v1_rougit():
    assert ecarts(SAIN, {"v2": None})


def test_non_arme_ou_injoignable_rougit(tmp_path):
    assert main(["--attendu", str(tmp_path / "absent.json")]) == 1
    assert main(["--url", "http://127.0.0.1:9", "--attendu", str(ATTENDU)]) == 1
