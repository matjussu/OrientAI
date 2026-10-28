"""Chaînes de procédure du lot L4 (construites par docs/couverture/l4/chaines/, posées dans src/v2 par le train P2, B220) :
chaque citation est extraite de son brut, jamais tapée.

Les bruts sont hors git (data/raw/couverture_l4/) : sans eux, seule la falsification de l'extracteur est jouée.
"""
import json
import sys
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "docs/couverture/l4/chaines"))
import construire_chaines as cc  # noqa: E402

NOMS = ("droit", "ecoles_art", "iep", "travail_social")
CHAINES = sorted(p for p in cc.SORTIE.glob("*_chaine.json") if p.name.removesuffix("_chaine.json") in NOMS)
BRUTS_LA = all((cc.RAW / nom).exists() for nom, _ in cc.BRUTS.values())


def test_quatre_chaines_et_des_regles():
    assert [p.name for p in CHAINES] == ["droit_chaine.json", "ecoles_art_chaine.json", "iep_chaine.json",
                                         "travail_social_chaine.json"]
    for p in CHAINES:
        c = json.loads(p.read_text(encoding="utf-8"))
        assert c["regles"] and all(r["citation"] and r["source"] in c["sources"] for r in c["regles"])


@pytest.mark.skipif(not BRUTS_LA, reason="bruts des chaînes L4 absents (hors git)")
def test_les_fichiers_ecrits_sont_ceux_que_les_bruts_donnent():
    reconstruites = cc.chaines()
    for p in CHAINES:
        assert json.loads(p.read_text(encoding="utf-8")) == reconstruites[p.name.removesuffix("_chaine.json")]


def test_un_passage_absent_fait_echouer_l_extraction():
    """Falsification : un début de citation qui n'est pas dans le texte arrête la construction (rien n'est comblé)."""
    texte = "Le diplôme national des métiers d'art et du design est un diplôme national de l'enseignement supérieur."
    assert cc._passage(texte, "Le diplôme national", "supérieur.", "essai") == texte
    with pytest.raises(ValueError, match="introuvable"):
        cc._passage(texte, "Le diplôme d'État", "supérieur.", "essai")
