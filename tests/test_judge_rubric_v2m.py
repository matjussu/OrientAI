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


# ── retouche 1 (ordre 2026-10-14-1125) : le juge voit les cartes de formation ─────────────────
def test_rubric_v2m_dit_que_les_cartes_font_partie_de_la_reponse():
    assert "font partie de la" in j.RUBRIC_V2M and "ne pénalise pas leur absence dans le texte" in j.RUBRIC_V2M
    assert "Parcoursup, bac, BUT, BTS, IUT, licence, master et L1" in j.RUBRIC_V2M


def _tour(fichier: str, id_: str):
    from pathlib import Path
    p = Path(__file__).resolve().parents[1] / "results/multiversion/2026-10-13_recette_v2l" / fichier
    return next(json.loads(lg) for lg in p.read_text(encoding="utf-8").splitlines() if f'"{id_}"' in lg)


def test_temoin_v_inf_01_rendu_avec_ses_cartes():
    import pytest

    from src.api import forme
    from src.eval.multiversion import juge
    try:
        con = juge._connexion_base_du_banc()
    except SystemExit:
        pytest.skip("base locale différente de celle de la v2m")
    rec = _tour("v2l__vertical.jsonl", "V-INF-01")
    vues = juge.cartes_eleve(rec["trace"], con)
    attendues = [f["nom"] for b in forme.formations(rec["trace"], con)["blocs"] for f in b["formations"]]
    assert len(attendues) == len(rec["trace"]["designees"]) == 4
    assert all(n in vues for n in attendues) and "96 places" in vues and "Taux d'accès (2025) : 34 %" in vues
    p = juge.prompt_juge(rec, {"persona": "lyceen", "tags": []}, None, False, vues)
    assert juge.TITRE_CARTES in p and p.index(juge.TITRE_CARTES) > p.index("REPONSE DE L'ASSISTANT")
    # Contre-témoins : ChatGPT n'a pas de trace ; sans cartes, le prompt est celui d'avant, à l'octet.
    assert juge.cartes_eleve(_tour("chatgpt_web__vertical.jsonl", "V-INF-01").get("trace"), con) is None
    assert juge.prompt_juge(rec, {"persona": "lyceen", "tags": []}, None) == \
        juge.prompt_juge(rec, {"persona": "lyceen", "tags": []}, None, False, None)
    assert juge.TITRE_CARTES not in juge.prompt_juge(rec, {"persona": "lyceen", "tags": []}, None)


def test_collecter_lit_la_grille_de_son_passage(tmp_path, monkeypatch):
    from src.eval.multiversion import juge
    monkeypatch.setattr(juge, "RESULTATS", tmp_path)
    d = tmp_path / "tag" / "judge"
    (d / "verdicts").mkdir(parents=True)
    (d / "label_mapping.json").write_text(json.dumps({"a1": {"version": "v2m", "banc": "vertical", "id": "X", "turn": 0},
                                                     "a2": {"version": "v2l", "banc": "vertical", "id": "X", "turn": 0}}))
    (d / "rubrique.txt").write_text("v2m\n")
    (d / "verdicts" / "a1.json").write_text(json.dumps({"justesse": 5, "repond_question": 4, "clarte": 4,
                                                        "comprehension": 5, "refus": False, "erreur_factuelle": False}))
    (d / "verdicts" / "a2.json").write_text(json.dumps({"references": 5, "comprehension": 4, "expression": 4,
                                                        "couverture": 5}))
    r = juge.collecter("tag")
    assert r["verdicts"] == 1 and r["illisibles"] == ["a2.json"]      # un verdict de l'ancienne grille est refusé


def test_le_lot_texte_porte_la_rubrique_de_son_passage(tmp_path, monkeypatch):
    # Banc v2m2 du 14/10 : `texte_lot` écrivait `RUBRIC` en dur ; le .json portait RUBRIC_V2M, mais le juge lit le
    # .txt (juge_stdin.sh) et a noté les 192 tâches sur l'ancienne grille. Le .txt doit porter la rubrique du .json.
    from src.eval.multiversion import juge
    from src.eval.multiversion.lanceur import charger_banc
    monkeypatch.setattr(juge, "RESULTATS", tmp_path)
    monkeypatch.setattr(juge, "_connexion_base_du_banc", lambda: None)
    monkeypatch.setattr(juge, "cartes_eleve", lambda trace, con: None)
    monkeypatch.setattr(juge, "_cartes_vertical", lambda: {})
    item = charger_banc("vertical")[0][0]
    for rubrique, attendue, autre in (("v2m", j.RUBRIC_V2M, j.RUBRIC), ("standard", j.RUBRIC, j.RUBRIC_V2M)):
        d = tmp_path / rubrique
        d.mkdir()
        (d / "v2x__vertical.jsonl").write_text(json.dumps({"id": item["id"], "turn": 0, "question": "q", "answer": "r",
                                                          "history": [], "sources": []}) + "\n")
        juge.preparer(rubrique, "graine", rubrique=rubrique)
        lot = next((d / "judge" / "lots").glob("*.json"))
        txt = lot.with_suffix(".txt").read_text(encoding="utf-8")
        assert json.loads(lot.read_text(encoding="utf-8"))["rubrique"] == attendue
        assert attendue in txt and autre not in txt, rubrique


def test_preparer_refuse_un_lot_texte_sans_la_grille_demandee(tmp_path, monkeypatch):
    # Garde demandé par Jarvis le 14/10 : le témoin d'avant le banc v2m2 regardait les cartes, pas la grille. Falsifié
    # par injection : un `texte_lot` qui ignore la rubrique (le défaut du 14/10) doit faire refuser la préparation,
    # sans rien écrire.
    from src.eval import juge_e
    from src.eval.multiversion import juge
    from src.eval.multiversion.lanceur import charger_banc
    monkeypatch.setattr(juge, "RESULTATS", tmp_path)
    monkeypatch.setattr(juge, "_connexion_base_du_banc", lambda: None)
    monkeypatch.setattr(juge, "cartes_eleve", lambda trace, con: None)
    monkeypatch.setattr(juge, "_cartes_vertical", lambda: {})
    monkeypatch.setattr(juge, "texte_lot", lambda lot, rubrique=None: juge_e.texte_lot(lot))
    item = charger_banc("vertical")[0][0]
    d = tmp_path / "tag"
    d.mkdir()
    (d / "v2x__vertical.jsonl").write_text(json.dumps({"id": item["id"], "turn": 0, "question": "q", "answer": "r",
                                                      "history": [], "sources": []}) + "\n")
    import pytest
    with pytest.raises(SystemExit, match="ne porte pas la grille demandée"):
        juge.preparer("tag", "graine", rubrique="v2m")
    assert not (d / "judge" / "lots").exists() and not (d / "judge" / "label_mapping.json").exists()
    juge.preparer("tag", "graine", rubrique="standard")         # la grille standard, elle, est bien dans ce texte
    assert (d / "judge" / "label_mapping.json").exists()


def test_controler_lot_texte_exige_chaque_cle():
    from src.eval.multiversion import juge
    txt = "RUBRIQUE :\n" + j.RUBRIC_V2M
    juge.controler_lot_texte("l", txt, j.RUBRIC_V2M, j.CRITERIA_V2M)
    import pytest
    with pytest.raises(SystemExit, match="clarte"):
        juge.controler_lot_texte("l", txt.replace('"clarte":', '"lisibilite":'), j.RUBRIC_V2M.replace('"clarte":', '"lisibilite":'),
                                 j.CRITERIA_V2M)
