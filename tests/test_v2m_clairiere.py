"""v2m (ordre 2026-10-14-1040) : une source d'organisme Clairière n'est pas citée comme source. Le fait reste, la
parenthèse « (Clairière) » et la ligne du bloc « Sources » partent, et la source ne part pas au front.

Mesure d'origine (`docs/v2/mesures/clarte_v2m.json`, banc v2l) : « (Clairière) » cité dans 5 réponses sur 79, toutes par
`clairiere-reperes`. Levier de falsification : `ORIENTIA_SABOTAGE_V2=clairiere_citee`."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from src.v2 import verificateur as vf

RACINE = Path(__file__).resolve().parents[1]
SOURCES = {s["source_id"]: s for s in json.loads((RACINE / "data/procedures/sources.json").read_text(encoding="utf-8"))}
SECTIONS = {"cl-1": {"source_id": "clairiere-reperes"}, "cl-2": {"source_id": "clairiere-fonctionnement"},
            "sp-1": {"source_id": "sp-bourse-criteres-sociaux"}}
TEXTE = ("Le calendrier 2027 ouvre en janvier [[cl-1]]. La bourse dépend des revenus [[sp-1]].\n\n"
         "Je ne garde pas tes messages [[cl-2]].")


def _rendu(fonction: str, texte: str = TEXTE) -> tuple[str, list[dict]]:
    if fonction == "v06":
        return vf.rendre_citations_v06(texte, SECTIONS, SOURCES, {})[:2]
    return vf.rendre_citations(texte, SECTIONS, SOURCES)


def test_les_sources_clairiere_du_test_sont_les_seules_de_cet_organisme():
    """Le test porte sur les sources réelles : si une source change d'organisme, il doit le dire."""
    internes = sorted(s for s, x in SOURCES.items() if x["organisme"] == vf.ORGANISME_INTERNE)
    assert internes == ["clairiere-fonctionnement", "clairiere-reperes"]


@pytest.mark.parametrize("fonction", ["v06", "ancien"])
def test_clairiere_ni_citee_ni_listee_le_fait_reste(fonction):
    texte, proc = _rendu(fonction)
    assert "Clairière" not in texte
    assert "Le calendrier 2027 ouvre en janvier." in texte and "Je ne garde pas tes messages." in texte
    assert "La bourse dépend des revenus (Service-public.fr)." in texte
    assert "[[" not in texte
    assert [p["source_id"] for p in proc] == ["sp-bourse-criteres-sociaux"]
    assert texte.count("\n- ") == 1           # une seule ligne au bloc Sources


@pytest.mark.parametrize("fonction", ["v06", "ancien"])
def test_seulement_clairiere_pas_de_bloc_sources(fonction):
    t = "Je ne garde pas tes messages [[cl-2]]."
    texte, proc = _rendu(fonction, t)
    assert texte == "Je ne garde pas tes messages." and proc == []


def test_falsification_levier_clairiere_citee(monkeypatch):
    """Le levier remet l'ancien rendu : la garantie doit rougir (règle 9)."""
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "clairiere_citee")
    for fonction in ("v06", "ancien"):
        texte, proc = _rendu(fonction)
        assert "(Clairière)" in texte, fonction
        assert "clairiere-reperes" in [p["source_id"] for p in proc], fonction
