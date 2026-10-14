"""v2m (ordre 2026-10-14-1040) : rubrique du banc v2m en constante séparée ; `RUBRIC` reste à l'octet."""
from __future__ import annotations

import hashlib
import json
import re

from src.eval.battery import judge as j


def test_rubric_inchangee_a_l_octet():
    # Empreinte de `RUBRIC` relevée sur origin/main 104ef0a1 le 14/10 (a5f0a3fbca7f).
    assert hashlib.sha256(j.RUBRIC.encode()).hexdigest()[:12] == "a5f0a3fbca7f"
    assert j.CRITERIA == ["references", "comprehension", "expression", "couverture"]


def test_rubric_v2m_porte_ses_quatre_criteres_et_leurs_reperes():
    assert j.CRITERIA_V2M == ["justesse", "repond_question", "clarte", "comprehension"]
    for c in j.CRITERIA_V2M:
        bloc = j.RUBRIC_V2M.split(f"- {c} :")[1].split("\n- ")[0]
        for note in ("1 =", "3 =", "5 ="):
            assert note in bloc, (c, note)
    gabarit = json.loads(re.search(r"\{.*\}", j.RUBRIC_V2M.split("JSON :")[1], re.S).group(0)
                         .replace("n,", "1,").replace("n\n", "1\n").replace("bool", "false"))
    assert set(j.CRITERIA_V2M) <= set(gabarit) and "references" not in gabarit and "couverture" not in gabarit


def test_le_nombre_de_references_n_est_pas_recompense():
    assert "Le NOMBRE de références ne compte pas" in j.RUBRIC_V2M
    assert "avec chiffres utiles" not in j.RUBRIC_V2M       # l'ancre de quantité de `references`


def test_parse_verdict_v2m_et_ancien_chacun_sa_grille():
    v2m = json.dumps({"justesse": 5, "repond_question": 4, "clarte": 3, "comprehension": 5, "refus": False,
                      "erreur_factuelle": False, "erreur_detail": "", "commentaire": "ok"})
    ancien = json.dumps({"references": 5, "comprehension": 4, "expression": 4, "couverture": 5, "refus": False,
                         "erreur_factuelle": False, "erreur_detail": "", "cause_echec": "aucune", "commentaire": ""})
    assert "_parse_error" not in j.parse_verdict(v2m, j.CRITERIA_V2M)
    assert j.parse_verdict(ancien, j.CRITERIA_V2M).get("_parse_error")        # l'ancien format est refusé en v2m
    assert "_parse_error" not in j.parse_verdict(ancien)                        # défaut inchangé
    assert j.parse_verdict(v2m).get("_parse_error")
    assert j.parse_verdict(json.dumps({**json.loads(v2m), "clarte": True}), j.CRITERIA_V2M).get("_parse_error")
